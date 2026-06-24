from fastapi import FastAPI, APIRouter, HTTPException, Depends, Header, UploadFile, File
from fastapi.responses import FileResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Literal
import uuid
import shutil
from datetime import datetime, timezone, timedelta
from passlib.context import CryptContext
from jose import jwt, JWTError


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
JWT_SECRET = os.environ["JWT_SECRET"]
JWT_ALGORITHM = "HS256"
DEFAULT_ADMIN_EMAIL = os.environ["ADMIN_EMAIL"]
DEFAULT_ADMIN_PASSWORD = os.environ["ADMIN_PASSWORD"]

BANNER_URL = "https://customer-assets.emergentagent.com/job_page-regenerate/artifacts/7vnc1j0f_image.png"
LOGO_URL = "https://customer-assets.emergentagent.com/job_d50558cc-e916-4444-8a43-a379319ae40a/artifacts/xcfm0pge_New%20Rudralife%20final%20logo%20with%20tagline%20%28White%29.png"
WHATSAPP_NUMBER = "917208819922"
DATA_VERSION = "detail-badge-highlight-v15"
UPLOAD_DIR = ROOT_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

RUDRA_IMAGES = {
    "21": "https://rudralife.com/rudraksha-recommendation/images/rudraksha/21-Mukhi-Rudraksha.jpg",
    "indra": "https://rudralife.com/rudraksha-recommendation/images/rudraksha/Indramala.jpg",
    "variant_a": "https://rudralife.com/rudraksha-recommendation/images/rudraksha/Gold-Siddha-Mala.jpg",
    "variant_b": "https://rudralife.com/rudraksha-recommendation/images/rudraksha/Trijitu-Rudraksha.jpg",
    "mala": "https://rudralife.com/rudraksha-recommendation/images/rudraksha/Siddha-Mala-Without-Gold.jpg",
}

DOC_COPY = {
    "indramala": {
        "headline": "THE MALA YOU EARN",
        "subline": "Indra Mala, The Most Powerful Combination of 1 to 21 Mukhi",
        "text": "The market sells hundreds of Indra Malas a year. We make one. Maybe two. Because the moment you compromise on a single bead, you don't have an Indra Mala anymore, you have what the market is full of. Ours begins with a perfectly round 21 Mukhi from Nepal, a bead so rare that entire seasons pass without one worthy of carrying this mala's name. Around it, every Mukhi from 1 to 21, each one hand-picked, aura-tested, and energised with 1,25,000 chants. In 25 years, we have placed this in very few hands. The ones who hold it know exactly why.",
    },
    "21-mukhi": {
        "headline": "THE RAREST OF 21 MUKHI",
        "subline": "21 Mukhi Rudraksha, The Bead of Bhagwan Kuber",
        "text": "Most people will go their whole life without seeing a real one. This is Kuber's bead, the treasurer of the Devas himself, and it does something no other bead does. It doesn't just bring wealth. It teaches wealth to stay. We don't sell it to whoever asks. We hold it until the right hands arrive. The scriptures say this bead reaches only the fortunate. After 25 years of sourcing, we'll tell you the same thing. And what's here now may not be here next season.",
    },
    "22-mukhi": {
        "headline": "THE RAREST OF 22 MUKHI",
        "subline": "22 Mukhi Rudraksha, The Bead That Removes Fear of Death",
        "text": "Under every fear a person carries, there's one fear holding them all up. This bead works on that one. Blessed by Kaal Bhairav, Chandra Kuber and Vidya Lakshmi, it gives what no amount of wealth can: fearlessness, command, and the wisdom to protect what you've built. Think about it. Most people spend their lives guarding their wealth. The one who wears this bead is guarded by Bhairav himself. We've seen very few of these in 25 years. Even fewer have left our hands.",
    },
    "23-mukhi": {
        "headline": "THE RAREST OF 23 MUKHI",
        "subline": "23 Mukhi Rudraksha, The Bead of Charm, Command and Wealth",
        "text": "You've seen people like this. They walk into a room, and the room adjusts. That's not luck. That's alignment. This bead carries the blessing of Sneha Kuber and Adi Lakshmi, the first form of the Goddess, the one from whom all others came. It sharpens your presence. It pulls opportunity toward you. And it quietly removes the one thing that ruins capable people, the ego. Business, politics, creative work, wherever influence decides the outcome, this bead belongs. It won't make you louder. It'll make it impossible for you to ignore.",
    },
    "24-mukhi": {
        "headline": "THE RAREST OF 24 MUKHI",
        "subline": "24 Mukhi Rudraksha, The Bead of the Hundred Healers",
        "text": "There's a star in our scriptures called Shatabhisha. The hundred healers. This bead answers to that star. Blessed by Gaja Lakshmi and Amrit Kuber, it strengthens the body, steadies the heart, and opens the third eye, working on the Anahata and Ajna chakras at the same time, which almost no bead can do. We've noticed something over 25 years. The people who ask for this bead are doctors. Healers. The ones everyone else leans on. Because someone has to restore the one who restores others. Healing hands deserve a healing bead.",
    },
    "25-mukhi": {
        "headline": "THE RAREST OF 25 MUKHI",
        "subline": "25 Mukhi Rudraksha, The Bead That Clears Karmic Debt",
        "text": "Sometimes you've done everything right, and the door still won't open. Our scriptures have a name for that; the obstacle isn't from this life. This bead is blessed by Veer Kuber and Veer Lakshmi, the fearless forms of wealth, and it works where effort can't reach: on the karmic debt silently blocking what you've already earned. And once the path clears, you'll notice something. Prosperity stops needing to be chased. It starts arriving. The confidence that follows isn't the loud kind. It's the quiet kind, the kind that comes from knowing the road is finally open.",
    },
    "26-mukhi": {
        "headline": "THE RAREST OF 26 MUKHI",
        "subline": "26 Mukhi Rudraksha, The Bead of Certain Victory",
        "text": "Vijay means victory. But not the loud kind, the kind that's decided long before anyone sees it. Blessed by Vijaya Lakshmi and Vijay Kuber, aligned with Uttara Bhadrapada Nakshatra, this bead grants success in everything you take up. And it does one more thing, quietly. It dissolves the ego and the anger, because in 25 years, we've watched more winners destroyed by their own temper than by any rival. This is the breed of leaders who hold their ground without raising their voice. The victory it gives is calm. And it's complete.",
    },
    "27-mukhi": {
        "headline": "THE RAREST OF 27 MUKHI",
        "subline": "27 Mukhi Rudraksha, The Bead That Protects From Loss",
        "text": "Ask anyone who's built something. Earning wealth was one battle. Not losing it, that's the longer one. This bead is blessed by Dhan-Dhanya Lakshmi and Aishvarya Kuber, and aligned with Revati, the final Nakshatra, the star of completion. It doesn't just attract abundance. It seals it. Money that grows. A home that stays peaceful. Health that holds. Prosperity that covers everything, not just the account. For the one who wants wealth in every form and never wants to watch it slip away.",
    },
    "28-mukhi": {
        "headline": "THE RAREST OF 28 MUKHI",
        "subline": "28 Mukhi Rudraksha, The Bead of the Eight Lakshmis",
        "text": "Eight forms of Lakshmi. Wealth, courage, knowledge, victory, power, every blessing a human life can hold, carried in one bead. Blessed by Shakti Kuber and Ashta Lakshmi, and born under Abhijit, the one Nakshatra under which no endeavour fails. Now here's the honest part. We don't get one of these every season. We don't get one every few seasons. This is among the rarest things nature has ever made. And when one arrives, it's usually spoken for before most people even hear it exists.",
    },
    "nakshatra-mala": {
        "headline": "THE ONLY ONE ON THIS PLANET",
        "subline": "Nakshatra Mala, The Rarest Rudraksha Mala Ever Assembled",
        "text": "For years, this mala lived only in theory. Scholars reasoned that if there are 27 Nakshatras, nature must produce Rudraksha up to 27 Mukhi to represent them — but no one had ever gathered the beads beyond 21. In 2005, we did. Rudralife became the first, and still the only, organisation on this planet to assemble the complete mala: 1 to 27 Mukhi, all 27 Nakshatras. When you come for it, you are not buying a mala. You are buying 25 years of Rudralife's trust, knowledge, and research that no one else has ever done. There is no second one. Anywhere.",
    },
    "29-mukhi": {
        "headline": "THE RAREST OF 29 MUKHI",
        "subline": "29 Mukhi Rudraksha, The Bead of Supreme Rarity",
        "text": "The 29 Mukhi Rudraksha is kept for the rarest enquiries, the kind where availability, authenticity and destiny must all meet at the same time. It is a collector-level bead for people who understand that some Rudraksha are not simply bought; they are entrusted. Every detail deserves personal guidance, certification review and a private conversation before it leaves Rudralife's hands.",
    },
}



# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")  # Ignore MongoDB's _id field
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str


class Variant(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    image_url: str
    short_content: str
    image_urls: List[str] = Field(default_factory=list)
    eyebrow: str = ""
    button_label: str = ""
    specs_text: str = "Height: — | Dia: — | MM: —"
    sold_out: bool = False
    content_mode: Literal["paragraph", "points"] = "paragraph"
    bullet_points: List[str] = Field(default_factory=list)


def option_label(index: int) -> str:
    return f"Option {chr(65 + index)}"


class Product(BaseModel):
    model_config = ConfigDict(extra="ignore")

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    slug: str
    order: int
    title: str
    subtitle: str
    image_url: str
    summary: str
    full_content: str
    deity_title: str = "Sacred Association"
    deity_content: str = "This rare Rudraksha is presented with traditional reverence and expert-led guidance."
    detail_badge: str = "Lab-Certified • Expert Guided • Rare Selection"
    benefits: List[str] = Field(default_factory=list)
    alignment: Literal["image-left", "image-right"] = "image-left"
    show_variants: bool = True
    variants: List[Variant] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class ProductUpdate(BaseModel):
    title: str
    subtitle: str
    image_url: str
    summary: str
    full_content: str
    deity_title: str = "Sacred Association"
    deity_content: str = ""
    detail_badge: str = "Lab-Certified • Expert Guided • Rare Selection"
    benefits: List[str] = Field(default_factory=list)
    alignment: Literal["image-left", "image-right"]
    show_variants: bool = True
    variants: List[Variant] = Field(default_factory=list)


class SiteSettings(BaseModel):
    model_config = ConfigDict(extra="ignore")

    banner_url: str = BANNER_URL
    logo_url: str = LOGO_URL
    whatsapp_number: str = WHATSAPP_NUMBER
    hero_kicker: str = "Rudralife Sacred Collection"
    hero_title_line_1: str = "Higher Mukhi of"
    hero_title_line_2: str = "Rudralife"
    hero_title_line_3: str = "Rare Collection"
    hero_subtitle: str = "From 21 Mukhi to 29 Mukhi — premium, guided sacred beads."
    collection_eyebrow: str = "Sacred • Premium • Rare"
    collection_title_line_1: str = "Higher Mukhi of Rudralife"
    collection_title_line_2: str = "Rare Collection"
    collection_intro: str = "Each product opens into a dedicated detail page with a complete description, sacred association, benefits, inner product options and inquiry guidance."
    footer_address: str = "Rudralife, Mumbai, Maharashtra, India"
    footer_timing: str = "Monday to Saturday: 10:00 AM to 6:00 PM"
    telephone: str = "+91 72088 19922"
    email: EmailStr = "info@rudralife.com"
    website: str = "https://rudralife.com"
    facebook: str = "https://facebook.com/rudralife"
    linkedin: str = "https://linkedin.com/company/rudralife"
    youtube: str = "https://youtube.com/@rudralife"
    instagram: str = "https://instagram.com/rudralife"
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class AdminLogin(BaseModel):
    email: EmailStr
    password: str


class AdminToken(BaseModel):
    token: str
    email: EmailStr


class AdminProfile(BaseModel):
    email: EmailStr


def create_products() -> List[Product]:
    base = [
        ("21-mukhi", 1, "21 Mukhi Rudraksha", "For Generational Wealth & Supreme Prosperity", RUDRA_IMAGES["21"], "The rare 21 Mukhi is revered as a divine symbol of abundance, authority and auspicious growth.", "The 21 Mukhi Rudraksha is one of the most celebrated higher mukhi beads in the rare collection category. It is chosen by seekers, entrepreneurs, leaders and collectors who value prosperity with responsibility, graceful influence and long-term stability. At Rudralife, this bead is presented with emphasis on authenticity, guided recommendation and careful understanding of the wearer’s intention before selection.", "Lord Kubera — Guardian of Divine Wealth", "Traditionally, the 21 Mukhi Rudraksha is associated with Lord Kubera, the celestial treasurer and guardian of divine abundance. This sacred association makes the bead deeply respected for wealth consciousness, generosity, protection of resources and the ability to handle prosperity with balance.", ["Supports prosperity-oriented focus and confidence", "Traditionally valued for authority, abundance and stability", "Preferred by premium collectors for its rarity", "Best selected after expert recommendation and authenticity review"]),
        ("indramala", 2, "Indra Mala", "For Supreme Power, Prosperity & Divine Abundance", RUDRA_IMAGES["indra"], "A prestigious mala known for rare presence, spiritual grandeur and refined collector value.", "Indra Mala is an exclusive sacred arrangement made for seekers who want a powerful mala experience rather than a single bead presentation. It carries a regal visual identity and is suited for those who value spiritual presence, luxury, heritage and guided recommendation. Its beauty lies in the balanced arrangement, the premium finish and the sense of divine completeness it brings to a rare collection.", "Lord Indra — Symbol of Royal Energy", "Indra is revered as the king of the devas, representing command, prosperity, protection and celestial dignity. Indra Mala draws inspiration from this royal symbolism and is presented for clients seeking a sacred mala with grandeur, presence and auspicious energy.", ["Represents royal energy, confidence and prosperity", "A complete mala format for a refined sacred experience", "Ideal for collectors seeking visual grandeur", "Recommended through personal consultation for best alignment"]),
        ("22-mukhi", 3, "22 Mukhi Rudraksha", "Rare Collection for Protection & Fearless Progress", RUDRA_IMAGES["variant_a"], "A collector-grade higher mukhi bead for courage, protection and decisive movement.", "The 22 Mukhi Rudraksha is presented as an ultra-rare higher mukhi bead for advanced seekers and collectors. Its energy is described around fearlessness, protection, discipline and the ability to move through challenges with a steady mind. Because higher mukhi interpretations vary across traditions, Rudralife keeps this product recommendation-led and open for expert consultation.", "Kaal Bhairava Energy — Fearless Protection", "Many rare-bead traditions connect the 22 Mukhi with protective and transformative forms of divine energy, especially the fearless aspect of Kaal Bhairava. This association highlights protection, discipline, courage and the removal of hesitation during important life decisions.", ["Supports courage and protective awareness", "Suitable for serious seekers and rare bead collectors", "Traditionally connected with fearless forward movement", "Details like origin, certification and setting can be updated in admin"]),
        ("23-mukhi", 4, "23 Mukhi Rudraksha", "For Divine Direction & Exceptional Clarity", RUDRA_IMAGES["variant_b"], "A rare bead for seekers who want clarity, devotion and graceful expansion.", "The 23 Mukhi Rudraksha belongs to a highly selective rare collection range. It is positioned for people seeking clarity in decision-making, devotional discipline, refined intuition and purposeful expansion. The bead is best introduced through a guided conversation so the client understands its rarity, appearance, certification and suitability.", "Lord Vishnu — Preserver of Balance", "Rare Rudraksha traditions often describe the 23 Mukhi through the preserving and guiding energy of Lord Vishnu. This connection represents balance, clarity, dharma, protection and the wisdom to move forward without losing inner steadiness.", ["Promotes clarity, balance and disciplined growth", "Associated with preservation, direction and graceful progress", "A strong storytelling product for premium enquiry", "Can be paired with diamond or gold setting details in admin"]),
        ("24-mukhi", 5, "24 Mukhi Rudraksha", "For Elevated Wisdom & Inner Strength", RUDRA_IMAGES["mala"], "An exceptional higher mukhi bead crafted for refined spiritual aspiration.", "The 24 Mukhi Rudraksha is showcased as a rare bead for seekers who value wisdom, inner strength and elevated spiritual identity. It is suited for a premium landing page because it invites curiosity, consultation and personalised explanation. The final description can be refined in the backend with product-specific origin, size, setting and certification information.", "Gayatri Shakti — Illumination and Wisdom", "The 24-fold symbolism is often linked with illumination, sacred knowledge and the rhythm of disciplined spiritual practice. In a recommendation context, it may be presented as a bead for wisdom, pure intention and steady inner strength.", ["Supports wisdom-led decision making", "Presented for rare collection enquiry and consultation", "Works well for clients seeking spiritual refinement", "Admin can update exact gemstone, gold or diamond details"]),
        ("25-mukhi", 6, "25 Mukhi Rudraksha", "For Rare Blessings & Prosperous Alignment", RUDRA_IMAGES["21"], "An exclusive sacred bead for premium collectors and serious seekers.", "The 25 Mukhi Rudraksha is introduced as an exclusive higher mukhi bead for clients who want rarity, beauty and meaningful spiritual storytelling. It is ideal for a guided sales journey where the recommender explains its availability, authenticity, appearance and alignment with the client’s intention.", "Mahadev’s Grace — Rare Blessing", "In rare collection language, the 25 Mukhi may be described through the expansive grace of Mahadev. This association gives the product a sacred tone of blessing, maturity, prosperity and spiritual grounding.", ["Creates a strong premium rare-collection impression", "Suitable for collectors and high-intent enquiries", "Supports the idea of prosperity with spiritual grounding", "Content, pricing notes and certification can be edited anytime"]),
        ("26-mukhi", 7, "26 Mukhi Rudraksha", "For Authority, Abundance & Protection", RUDRA_IMAGES["variant_a"], "A rare collection highlight with a luxurious gold-bordered presentation.", "The 26 Mukhi Rudraksha is positioned for clients who appreciate authority, abundance and protective grace in one premium product story. It should be presented with careful language, expert verification and a personalised recommendation approach, especially when paired with gold, diamonds or a bespoke setting.", "Divine Authority — Command with Balance", "This bead can be introduced through the theme of divine authority: the ability to lead, protect, decide and grow while staying aligned with higher purpose. The devotional framing makes it suitable for business leaders, collectors and serious spiritual seekers.", ["Highlights authority, protection and abundance", "Strong product for bespoke jewellery presentation", "Suitable for clients seeking premium guided selection", "Admin can refine all claims based on Rudralife-approved tradition"]),
        ("27-mukhi", 8, "27 Mukhi Rudraksha", "For Divine Confidence & Rare Collector Value", RUDRA_IMAGES["variant_b"], "A premium higher mukhi display piece for sacred collectors.", "The 27 Mukhi Rudraksha is a rare showcase product that should feel private, premium and consultation-driven. Its landing page role is to create desire, trust and confidence before moving the client to direct recommendation. The product content can later be expanded with exact measurements, origin and setting details.", "Nakshatra Symbolism — Cosmic Order", "The number 27 naturally evokes the symbolism of the nakshatras, the lunar mansions used in Vedic tradition. This makes the bead’s story powerful for cosmic order, timing, clarity and the feeling of being guided by a larger spiritual rhythm.", ["Creates a refined cosmic and collector-focused story", "Encourages confidence and premium enquiry", "Useful for advanced seekers who appreciate Vedic symbolism", "Variant cards can display multiple settings or photographs"]),
        ("28-mukhi", 9, "28 Mukhi Rudraksha", "For Spiritual Power & Luxurious Rarity", RUDRA_IMAGES["mala"], "A rare premium listing designed for guided enquiry and expert recommendation.", "The 28 Mukhi Rudraksha is designed here as a luxury rare-collection product with a strong emphasis on private guidance. The content should inspire trust without overpromising. It can be updated from admin with the final spiritual note, certification, diamond details, gold setting and availability status.", "Sacred Expansion — Power with Devotion", "The 28 Mukhi can be framed as sacred expansion: a product that represents growth, devotion, protection and a higher sense of purpose. This makes it ideal for clients who want both rarity and a deeply respectful spiritual narrative.", ["Premium positioning for private recommendation", "Supports a luxury spiritual product experience", "Encourages WhatsApp consultation before purchase", "Admin can add exact product proof and final language"]),
        ("nakshatra-mala", 10, "Nakshatra Mala", "For Cosmic Alignment & Guided Sacred Rhythm", RUDRA_IMAGES["variant_b"], "A premium mala presentation inspired by nakshatra symbolism and curated guidance.", "Nakshatra Mala is introduced as a rare sacred mala for clients who appreciate cosmic order, meaningful arrangement and guided recommendation. This section is designed like Indra Mala with a dedicated detail page and carousel so the admin can upload multiple photographs, close-ups and hand-held views for a premium presentation.", "Nakshatra Symbolism — Cosmic Order", "The nakshatras represent the lunar rhythm and cosmic timing in Vedic tradition. Nakshatra Mala can be presented as a refined spiritual piece for seekers who want alignment, clarity and a sacred mala experience connected with cosmic guidance.", ["Dedicated mala-style product after 28 Mukhi", "Supports multiple carousel photographs", "Ideal for premium guided consultation", "Content and photos can be fully edited from admin"]),
        ("29-mukhi", 11, "29 Mukhi Rudraksha", "For Supreme Rarity & Bespoke Recommendation", RUDRA_IMAGES["21"], "The top rare collection listing for private enquiry and curated recommendation.", "The 29 Mukhi Rudraksha is presented as the pinnacle of this rare collection page. It should feel bespoke, discreet and extraordinary. The page gives enough information to inspire enquiry while leaving final selection, authenticity, price and recommendation for a personal conversation with Rudralife’s team.", "Supreme Rare Energy — Bespoke Guidance", "As the final product in this sequence, the 29 Mukhi is best framed as a supreme rare-energy bead requiring respectful handling and expert-led recommendation. Its divine association can be finalised by Rudralife based on the lineage and product documentation used for the actual bead.", ["Top-tier rare collection product for serious buyers", "Best suited for private, expert-led consultation", "Allows bespoke details like diamonds, gold and certification", "Creates a premium endpoint for the landing page journey"]),
    ]
    products = []
    option_counts = {
        "21-mukhi": 4,
        "22-mukhi": 1,
        "23-mukhi": 2,
        "24-mukhi": 1,
        "25-mukhi": 2,
        "26-mukhi": 1,
        "27-mukhi": 1,
        "28-mukhi": 1,
        "29-mukhi": 1,
    }
    option_images = [RUDRA_IMAGES["21"], RUDRA_IMAGES["variant_a"], RUDRA_IMAGES["variant_b"], RUDRA_IMAGES["mala"]]
    mala_slugs = {"indramala", "nakshatra-mala"}
    carousel_images = [RUDRA_IMAGES["indra"], RUDRA_IMAGES["variant_a"], RUDRA_IMAGES["variant_b"], RUDRA_IMAGES["mala"], RUDRA_IMAGES["21"], RUDRA_IMAGES["variant_a"], RUDRA_IMAGES["variant_b"]]
    for slug, order, title, subtitle, image_url, summary, full_content, deity_title, deity_content, benefits in base:
        if slug == "29-mukhi":
            alignment = "image-left"
        elif slug == "nakshatra-mala":
            alignment = "image-right"
        else:
            alignment = "image-left" if order % 2 == 1 else "image-right"
        show_variants = slug not in mala_slugs
        if slug in mala_slugs:
            carousel_count = 7 if slug == "indramala" else 5
            label = "Indra Mala" if slug == "indramala" else "Nakshatra Mala"
            copy = DOC_COPY.get(slug, {"headline": f"Rare Collection {order:02d}", "subline": subtitle, "text": summary})
            variants = [
                Variant(
                    title=copy["subline"],
                    image_url=carousel_images[i % len(carousel_images)],
                    image_urls=[carousel_images[i % len(carousel_images)]],
                    short_content=copy["text"],
                    eyebrow=copy["headline"],
                    button_label=f"{label} {i + 1}",
                )
                for i in range(carousel_count)
            ]
        else:
            count = option_counts.get(slug, 1)
            mukhi_number = title.split(" ")[0]
            copy = DOC_COPY.get(slug, {"headline": f"THE RAREST OF {mukhi_number} MUKHI", "subline": subtitle, "text": summary})
            variants = [
                Variant(
                    title=copy["subline"],
                    image_url=option_images[i % len(option_images)],
                    image_urls=[option_images[i % len(option_images)], option_images[(i + 1) % len(option_images)]],
                    short_content=copy["text"],
                    eyebrow=copy["headline"],
                    button_label=f"{mukhi_number} #{i + 1}",
                )
                for i in range(count)
            ]
        products.append(Product(slug=slug, order=order, title=title, subtitle=subtitle, image_url=image_url, summary=summary, full_content=full_content, deity_title=deity_title, deity_content=deity_content, benefits=benefits, alignment=alignment, show_variants=show_variants, variants=variants))
    return products




def merge_variant_for_seed(existing: Optional[dict], default: Variant) -> dict:
    merged = default.model_dump()
    if not existing:
        return merged
    for field in ["id", "title", "image_url", "short_content", "eyebrow", "button_label", "specs_text", "content_mode"]:
        value = existing.get(field)
        if value not in (None, "", []):
            merged[field] = value
    if existing.get("sold_out") is not None:
        merged["sold_out"] = bool(existing.get("sold_out"))
    if existing.get("bullet_points"):
        merged["bullet_points"] = existing.get("bullet_points")
    existing_images = existing.get("image_urls") or []
    if existing_images:
        merged["image_urls"] = existing_images
    elif existing.get("image_url"):
        fallback_images = default.image_urls or [default.image_url]
        merged["image_urls"] = [existing["image_url"], *fallback_images[1:]]
    return merged


def merge_product_for_seed(existing: Optional[dict], default: Product) -> dict:
    merged = default.model_dump()
    if not existing:
        return merged
    preserve_fields = [
        "id", "title", "subtitle", "image_url", "summary", "full_content", "deity_title", "deity_content",
        "benefits", "alignment", "show_variants", "created_at", "updated_at", "detail_badge"
    ]
    for field in preserve_fields:
        value = existing.get(field)
        if value not in (None, "", []):
            merged[field] = value
    existing_variants = existing.get("variants") or []
    default_variants = default.variants or []
    variant_count = max(len(existing_variants), len(default_variants))
    merged_variants = []
    for index in range(variant_count):
        existing_variant = existing_variants[index] if index < len(existing_variants) else None
        default_variant = default_variants[index] if index < len(default_variants) else Variant(title="New Option", image_url=merged.get("image_url", ""), short_content="", image_urls=[])
        merged_variants.append(merge_variant_for_seed(existing_variant, default_variant))
    merged["variants"] = merged_variants
    return merged

async def seed_data():
    admin = await db.admins.find_one({"email": DEFAULT_ADMIN_EMAIL}, {"_id": 0})
    if not admin:
        await db.admins.insert_one({"email": DEFAULT_ADMIN_EMAIL, "password_hash": pwd_context.hash(DEFAULT_ADMIN_PASSWORD), "created_at": datetime.now(timezone.utc).isoformat()})

    settings = await db.settings.find_one({"type": "site"}, {"_id": 0})
    count = await db.products.count_documents({})
    nakshatra = await db.products.find_one({"slug": "nakshatra-mala"}, {"_id": 0, "variants": 1})
    indra = await db.products.find_one({"slug": "indramala"}, {"_id": 0, "variants": 1})
    sample_variant_doc = await db.products.find_one({"show_variants": True, "variants.0.image_urls.1": {"$exists": True}}, {"_id": 0, "slug": 1})
    sample_eyebrow_doc = await db.products.find_one({"variants.0.eyebrow": {"$exists": True, "$ne": ""}}, {"_id": 0, "slug": 1})
    sample_label_doc = await db.products.find_one({"slug": "21-mukhi", "variants.0.title": "21 Mukhi Rudraksha, The Bead of Bhagwan Kuber", "variants.0.button_label": "21 #1", "variants.0.eyebrow": "THE RAREST OF 21 MUKHI"}, {"_id": 0, "slug": 1})
    products_need_refresh = (
        count == 0
        or not settings
        or settings.get("data_version") != DATA_VERSION
        or not nakshatra
        or ((len(indra.get("variants", [])) < 7) if indra else True)
        or not sample_variant_doc
        or not sample_eyebrow_doc
        or not sample_label_doc
    )
    if products_need_refresh:
        for product in create_products():
            existing_product = await db.products.find_one({"slug": product.slug}, {"_id": 0})
            seed_doc = merge_product_for_seed(existing_product, product)
            await db.products.update_one({"slug": product.slug}, {"$set": seed_doc}, upsert=True)

    if not settings:
        settings_doc = SiteSettings().model_dump()
        settings_doc["type"] = "site"
        settings_doc["data_version"] = DATA_VERSION
        await db.settings.insert_one(settings_doc)
    elif settings.get("data_version") != DATA_VERSION or products_need_refresh:
        await db.settings.update_one({"type": "site"}, {"$set": {"data_version": DATA_VERSION, "banner_url": BANNER_URL}})


def create_token(email: str) -> str:
    payload = {"sub": email, "exp": datetime.now(timezone.utc) + timedelta(hours=12)}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)


async def require_admin(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Admin login required")
    token = authorization.replace("Bearer ", "", 1)
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        email = payload.get("sub")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid admin session")
    admin = await db.admins.find_one({"email": email}, {"_id": 0, "password_hash": 0})
    if not admin:
        raise HTTPException(status_code=401, detail="Admin not found")
    return admin

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Rudralife Rare Collection API"}


@api_router.get("/site")
async def get_site():
    products = await db.products.find({}, {"_id": 0}).sort("order", 1).to_list(100)
    settings = await db.settings.find_one({"type": "site"}, {"_id": 0})
    if not settings:
        settings = SiteSettings().model_dump()
    settings.pop("type", None)
    return {"products": products, "settings": settings}


@api_router.get("/products/{slug}", response_model=Product)
async def get_product(slug: str):
    product = await db.products.find_one({"slug": slug}, {"_id": 0})
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@api_router.post("/admin/login", response_model=AdminToken)
async def admin_login(payload: AdminLogin):
    admin = await db.admins.find_one({"email": payload.email}, {"_id": 0})
    if not admin or not pwd_context.verify(payload.password, admin["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return AdminToken(token=create_token(payload.email), email=payload.email)


@api_router.get("/admin/me", response_model=AdminProfile)
async def admin_me(admin=Depends(require_admin)):
    return AdminProfile(email=admin["email"])


@api_router.put("/admin/products/{slug}", response_model=Product)
async def update_product(slug: str, payload: ProductUpdate, admin=Depends(require_admin)):
    existing = await db.products.find_one({"slug": slug}, {"_id": 0})
    if not existing:
        raise HTTPException(status_code=404, detail="Product not found")
    update_doc = payload.model_dump()
    update_doc["updated_at"] = datetime.now(timezone.utc).isoformat()
    await db.products.update_one({"slug": slug}, {"$set": update_doc})
    updated = await db.products.find_one({"slug": slug}, {"_id": 0})
    return updated


@api_router.put("/admin/settings", response_model=SiteSettings)
async def update_settings(payload: SiteSettings, admin=Depends(require_admin)):
    doc = payload.model_dump()
    doc["updated_at"] = datetime.now(timezone.utc).isoformat()
    await db.settings.update_one({"type": "site"}, {"$set": doc}, upsert=True)
    return SiteSettings(**doc)


@api_router.post("/admin/upload")
async def upload_image(file: UploadFile = File(...), admin=Depends(require_admin)):
    suffix = Path(file.filename or "image").suffix.lower() or ".jpg"
    common_image_suffixes = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".svg", ".heic", ".heif", ".avif", ".tif", ".tiff"}
    is_image_content = bool(file.content_type and file.content_type.startswith("image/"))
    if not is_image_content and suffix not in common_image_suffixes:
        raise HTTPException(status_code=400, detail="Only image uploads are allowed")
    if suffix not in common_image_suffixes:
        suffix = ".jpg"
    safe_name = f"{uuid.uuid4()}{suffix}"
    destination = UPLOAD_DIR / safe_name
    with destination.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    return {"url": f"/api/uploads/{safe_name}", "filename": safe_name}


@api_router.get("/uploads/{filename}")
async def get_uploaded_image(filename: str):
    path = UPLOAD_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="Image not found")
    return FileResponse(path)

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    # Convert to dict and serialize datetime to ISO string for MongoDB
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    # Exclude MongoDB's _id field from the query results
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    # Convert ISO string timestamps back to datetime objects
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@app.on_event("startup")
async def startup_seed():
    await seed_data()

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()