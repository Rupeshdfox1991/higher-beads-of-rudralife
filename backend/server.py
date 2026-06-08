from fastapi import FastAPI, APIRouter, HTTPException, Depends, Header
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional, Literal
import uuid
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

BANNER_URL = "https://customer-assets.emergentagent.com/job_d50558cc-e916-4444-8a43-a379319ae40a/artifacts/hpl2r76h_IMG_3659.jpeg"
LOGO_URL = "https://customer-assets.emergentagent.com/job_d50558cc-e916-4444-8a43-a379319ae40a/artifacts/xcfm0pge_New%20Rudralife%20final%20logo%20with%20tagline%20%28White%29.png"
WHATSAPP_NUMBER = "917208819922"

RUDRA_IMAGES = {
    "21": "https://rudralife.com/rudraksha-recommendation/images/rudraksha/21-Mukhi-Rudraksha.jpg",
    "indra": "https://rudralife.com/rudraksha-recommendation/images/rudraksha/Indramala.jpg",
    "variant_a": "https://rudralife.com/rudraksha-recommendation/images/rudraksha/Gold-Siddha-Mala.jpg",
    "variant_b": "https://rudralife.com/rudraksha-recommendation/images/rudraksha/Trijitu-Rudraksha.jpg",
    "mala": "https://rudralife.com/rudraksha-recommendation/images/rudraksha/Siddha-Mala-Without-Gold.jpg",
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
    alignment: Literal["image-left", "image-right"]
    show_variants: bool = True
    variants: List[Variant] = []


class SiteSettings(BaseModel):
    model_config = ConfigDict(extra="ignore")

    banner_url: str = BANNER_URL
    logo_url: str = LOGO_URL
    whatsapp_number: str = WHATSAPP_NUMBER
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
        ("21-mukhi", 1, "21 Mukhi Rudraksha", "For Generational Wealth & Supreme Prosperity", RUDRA_IMAGES["21"], "The rare 21 Mukhi is revered as a divine symbol of abundance, authority and auspicious growth.", "21 Mukhi Rudraksha is traditionally associated with Lord Kubera, the keeper of divine wealth. It is treasured by seekers, leaders and collectors for prosperity consciousness, stability, confidence and rare spiritual protection. Rudralife recommends wearing such higher mukhi beads only after expert guidance and authenticity checks."),
        ("indramala", 2, "Indra Mala", "For Supreme Power, Prosperity & Divine Abundance", RUDRA_IMAGES["indra"], "A prestigious mala known for rare presence, spiritual grandeur and refined collector value.", "Indra Mala is considered a highly significant sacred arrangement for those seeking divine abundance, inner command and uplifted spiritual presence. It is presented here as an exclusive rare collection piece with expert recommendation support."),
        ("22-mukhi", 3, "22 Mukhi Rudraksha", "Rare Collection for Protection & Fearless Progress", RUDRA_IMAGES["variant_a"], "A collector-grade higher mukhi bead for courage, protection and decisive movement.", "22 Mukhi Rudraksha is a rare higher mukhi offering traditionally valued for strong protective energy, fearlessness and stability during major life decisions. Because higher mukhi interpretations vary by lineage, Rudralife presents this as a rare collection product to be reviewed by an expert before purchase."),
        ("23-mukhi", 4, "23 Mukhi Rudraksha", "For Divine Direction & Exceptional Clarity", RUDRA_IMAGES["variant_b"], "A rare bead for seekers who want clarity, devotion and graceful expansion.", "23 Mukhi Rudraksha is regarded in rare bead traditions as a powerful spiritual support for clarity, discipline and purposeful growth. This premium collection piece is ideal for collectors and advanced seekers who value verified sourcing and guided selection."),
        ("24-mukhi", 5, "24 Mukhi Rudraksha", "For Elevated Wisdom & Inner Strength", RUDRA_IMAGES["mala"], "An exceptional higher mukhi bead crafted for refined spiritual aspiration.", "24 Mukhi Rudraksha is presented as a very rare collector category. It is described with emphasis on wisdom, inner strength and balanced prosperity. Exact recommendation should be personalised after discussion with a Rudralife recommender."),
        ("25-mukhi", 6, "25 Mukhi Rudraksha", "For Rare Blessings & Prosperous Alignment", RUDRA_IMAGES["21"], "An exclusive sacred bead for premium collectors and serious seekers.", "25 Mukhi Rudraksha belongs to a rare higher mukhi range. It is suitable for a landing-page showcase where the final spiritual description, certification details, diamond setting and pricing can be refined directly from the admin panel."),
        ("26-mukhi", 7, "26 Mukhi Rudraksha", "For Authority, Abundance & Protection", RUDRA_IMAGES["variant_a"], "A rare collection highlight with a luxurious gold-bordered presentation.", "26 Mukhi Rudraksha is positioned as an exclusive higher mukhi product for authority, abundance and protective grace. Add exact origin, certification, diamonds and custom setting details from the admin backend whenever available."),
        ("27-mukhi", 8, "27 Mukhi Rudraksha", "For Divine Confidence & Rare Collector Value", RUDRA_IMAGES["variant_b"], "A premium higher mukhi display piece for sacred collectors.", "27 Mukhi Rudraksha is part of the rare collection experience. The admin panel allows Rudralife to update the complete product note, bead photograph, left/right layout and detailed consultation language as needed."),
        ("28-mukhi", 9, "28 Mukhi Rudraksha", "For Spiritual Power & Luxurious Rarity", RUDRA_IMAGES["mala"], "A rare premium listing designed for guided enquiry and expert recommendation.", "28 Mukhi Rudraksha is showcased as an ultra-rare bead for expert-guided selection. Use the inquiry flow to move interested clients directly to WhatsApp consultation and final product guidance."),
        ("29-mukhi", 10, "29 Mukhi Rudraksha", "For Supreme Rarity & Bespoke Recommendation", RUDRA_IMAGES["21"], "The top rare collection listing for private enquiry and curated recommendation.", "29 Mukhi Rudraksha is presented as a bespoke rare collection product. Detailed content, diamond setting details, certification notes and premium photographs can be edited from the backend admin panel."),
    ]
    products = []
    for slug, order, title, subtitle, image_url, summary, full_content in base:
        alignment = "image-left" if order % 2 == 1 else "image-right"
        show_variants = slug != "indramala"
        variants = [] if not show_variants else [
            Variant(title=f"{title} — Gold Setting", image_url=RUDRA_IMAGES["variant_a"], short_content="Premium gold-bordered collection view with editable diamond and certification notes."),
            Variant(title=f"{title} — Collector Selection", image_url=RUDRA_IMAGES["variant_b"], short_content="Second inner option for private enquiry, recommendation and product comparison."),
        ]
        products.append(Product(slug=slug, order=order, title=title, subtitle=subtitle, image_url=image_url, summary=summary, full_content=full_content, alignment=alignment, show_variants=show_variants, variants=variants))
    return products


async def seed_data():
    admin = await db.admins.find_one({"email": DEFAULT_ADMIN_EMAIL}, {"_id": 0})
    if not admin:
        await db.admins.insert_one({"email": DEFAULT_ADMIN_EMAIL, "password_hash": pwd_context.hash(DEFAULT_ADMIN_PASSWORD), "created_at": datetime.now(timezone.utc).isoformat()})

    count = await db.products.count_documents({})
    if count == 0:
        await db.products.insert_many([p.model_dump() for p in create_products()])

    settings = await db.settings.find_one({"type": "site"}, {"_id": 0})
    if not settings:
        settings_doc = SiteSettings().model_dump()
        settings_doc["type"] = "site"
        await db.settings.insert_one(settings_doc)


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