import { Fragment, useEffect, useMemo, useRef, useState } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route, Link, useLocation, useNavigate, useParams } from "react-router-dom";
import axios from "axios";
import useSWR from "swr";
import { ArrowRight, ChevronLeft, ChevronRight, Edit3, Eye, Facebook, Globe2, Instagram, Linkedin, LogOut, Mail, Menu, Phone, Save, ShieldCheck, Sparkles, Upload, Youtube } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;
const fetcher = (url) => axios.get(url).then((response) => response.data);

const ADMIN_PATH = "/rudralife-backend-control";

const ScrollToTop = () => {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);
  return null;
};

const whatsappLink = (number, text = "Namaste Rudralife, I want guidance for Higher Mukhi Rare Collection.") =>
  `https://wa.me/${String(number || "917208819922").replace(/\D/g, "")}?text=${encodeURIComponent(text)}`;

const formatWhatsappNumber = (number) => {
  const digits = String(number || "917208819922").replace(/\D/g, "");
  return digits.startsWith("91") && digits.length === 12 ? `+91 ${digits.slice(2, 7)} ${digits.slice(7)}` : `+${digits}`;
};

const LoadingState = () => (
  <div className="loading-state" data-testid="loading-state">
    <div className="loading-bead" />
    <p data-testid="loading-text">Preparing the Rare Collection...</p>
  </div>
);

const getVariantImages = (variant) => (variant?.image_urls?.length ? variant.image_urls : [variant?.image_url]).filter(Boolean);

const getProductNumber = (product) => product?.title?.match(/^\d+/)?.[0] || product?.title?.split(" ")?.[0] || "";

const isMalaProduct = (product) => ["indramala", "nakshatra-mala"].includes(product?.slug);

const ProductTitle = ({ product }) => {
  const slugNumber = product.slug?.match(/^(\d+)-mukhi$/)?.[1];
  if (slugNumber) {
    const rest = product.title.replace(/^\S+\s+/, "");
    return <><span className="title-number">{slugNumber}</span> {rest}</>;
  }
  const match = product.title.match(/^(\d+)(.*)$/);
  if (!match) return product.title;
  return <><span className="title-number">{match[1]}</span>{match[2]}</>;
};

const StyledTextTitle = ({ text }) => {
  const parts = String(text || "").split(/(\b\d{1,2}\b)/g);
  return <>{parts.map((part, index) => /^\d{1,2}$/.test(part) ? <span key={`${part}-${index}`} className="inline-title-number">{part}</span> : part)}</>;
};

const normalizeRichTextTags = (text = "") => String(text || "")
  .replace(/(^|\s)(red|gold|bold|mark)\]/gi, "$1[$2]")
  .replace(/(^|\s)\/(red|gold|bold|mark)\]/gi, "$1[/$2]");

const cleanVisualTags = (text = "") => normalizeRichTextTags(text).replace(/\[(?:\/?)(?:red|gold|bold|mark)\]/gi, "");

const renderTextWithBreaks = (text = "", keyPrefix = "plain") => String(text).split(/(\n+)/).map((part, index) => {
  if (/^\n+$/.test(part)) {
    return Array.from({ length: part.length }).map((_, breakIndex) => <br key={`${keyPrefix}-br-${index}-${breakIndex}`} />);
  }
  return <Fragment key={`${keyPrefix}-txt-${index}`}>{part}</Fragment>;
});

const renderRichText = (text = "") => {
  const normalizedText = normalizeRichTextTags(text);
  const nodes = [];
  const pattern = /\[red\]([\s\S]*?)\[\/red\]|\[gold\]([\s\S]*?)\[\/gold\]|\[bold\]([\s\S]*?)\[\/bold\]|\[mark\]([\s\S]*?)\[\/mark\]/gi;
  let lastIndex = 0;
  let match;
  while ((match = pattern.exec(normalizedText)) !== null) {
    if (match.index > lastIndex) nodes.push(renderTextWithBreaks(normalizedText.slice(lastIndex, match.index), `plain-${match.index}`));
    if (match[1]) nodes.push(<span className="text-red" key={`r-${match.index}`}>{renderRichText(match[1])}</span>);
    if (match[2]) nodes.push(<span className="text-gold" key={`g-${match.index}`}>{renderRichText(match[2])}</span>);
    if (match[3]) nodes.push(<strong className="text-bold" key={`b-${match.index}`}>{renderRichText(match[3])}</strong>);
    if (match[4]) nodes.push(<mark key={`m-${match.index}`}>{renderRichText(match[4])}</mark>);
    lastIndex = pattern.lastIndex;
  }
  if (lastIndex < normalizedText.length) nodes.push(renderTextWithBreaks(normalizedText.slice(lastIndex), `plain-end-${lastIndex}`));
  return nodes;
};

const renderPointLines = (value = "") => value.split("\n").map((line) => line.trim()).filter(Boolean);


const RichTextInput = ({ value, onChange, testId, multiline = false }) => {
  const ref = useRef(null);
  const wrap = (tag) => {
    const element = ref.current;
    const start = element?.selectionStart ?? value.length;
    const end = element?.selectionEnd ?? value.length;
    const selected = value.slice(start, end) || "text";
    const next = `${value.slice(0, start)}[${tag}]${selected}[/${tag}]${value.slice(end)}`;
    onChange(next);
    setTimeout(() => element?.focus(), 0);
  };
  const inputProps = { ref, value, onChange: (event) => onChange(event.target.value), "data-testid": testId };
  return (
    <div className="rich-input" data-testid={`${testId}-rich-wrapper`}>
      <div className="format-toolbar">
        <button type="button" onClick={() => wrap("red")}>Red</button>
        <button type="button" onClick={() => wrap("gold")}>Gold</button>
        <button type="button" onClick={() => wrap("bold")}>Bold</button>
        <button type="button" onClick={() => wrap("mark")}>Highlight</button>
      </div>
      {multiline ? <textarea {...inputProps} /> : <input {...inputProps} />}
    </div>
  );
};

const ProductImage = ({ src, images = [], alt, testId, compact = false }) => {
  const slides = useMemo(() => (images?.length ? images : [src]).filter(Boolean), [images, src]);
  const [slideIndex, setSlideIndex] = useState(0);
  useEffect(() => {
    const timer = setInterval(() => setSlideIndex((current) => (slides.length > 1 ? (current + 1) % slides.length : 0)), 3000);
    return () => clearInterval(timer);
  }, [slides.length]);
  useEffect(() => {
    slides.slice(0, 2).forEach((imageUrl) => {
      const image = new Image();
      image.src = imageUrl;
    });
  }, [slides]);
  const activeSrc = slides[slideIndex % Math.max(slides.length, 1)] || src;
  return (
    <div className={`product-image-frame ${compact ? "compact" : ""}`} data-testid={`${testId}-frame`}>
      <img src={activeSrc} alt={alt} data-testid={testId} loading={compact ? "lazy" : "eager"} decoding="async" fetchPriority={compact ? "low" : "high"} />
    </div>
  );
};

const BrownLogoText = ({ testId = "brown-logo-text" }) => (
  <div className="brown-logo-text" data-testid={testId}>Rudralife®</div>
);

const InquiryModal = ({ product, settings, onClose }) => {
  if (!product) return null;
  const target = product.title || "Higher Mukhi Rare Collection";
  return (
    <div className="modal-backdrop" data-testid="thank-you-modal">
      <div className="thank-card" data-testid="thank-you-card">
        <button className="modal-close" data-testid="thank-you-close-button" onClick={onClose}>×</button>
        <div className="om-mark" data-testid="thank-you-om">ॐ</div>
        <BrownLogoText testId="thank-you-logo" />
        <p className="eyebrow" data-testid="thank-you-namaste">Namaste</p>
        <h2 data-testid="thank-you-title">Thank You</h2>
        <p data-testid="thank-you-message">
          You selected <strong>{target}</strong>. If you like this bead, you can ask questions, request a recommendation, or discuss purchase guidance with our recommender.
        </p>
        <p className="modal-whatsapp-number" data-testid="thank-you-whatsapp-number">WhatsApp: {formatWhatsappNumber(settings?.whatsapp_number)}</p>
        <div className="pointing" data-testid="whatsapp-finger">👇 Tap below to open WhatsApp chat directly</div>
        <a className="whatsapp-cta" data-testid="thank-you-whatsapp-button" href={whatsappLink(settings?.whatsapp_number, `Namaste Rudralife, I like ${target}. Please guide me.`)} target="_blank" rel="noreferrer">
          Speak with our Recommender on WhatsApp
        </a>
      </div>
    </div>
  );
};

const Header = ({ settings }) => (
  <header className="topbar" data-testid="site-header">
    <Link to="/" className="brand" data-testid="home-logo-link">
      <img src={settings?.logo_url} alt="Rudralife" data-testid="header-logo" />
    </Link>
    <nav className="desktop-nav" data-testid="desktop-navigation">
      <a href="#collection" data-testid="nav-collection-link">Rare Collection</a>
      <a href="#footer" data-testid="nav-contact-link">Contact</a>
    </nav>
  </header>
);

const Hero = ({ settings }) => (
  <section className="hero" data-testid="hero-section">
    <img src={settings?.banner_url} alt="Rudralife Higher Mukhi Rare Collection" data-testid="hero-banner-image" fetchPriority="high" decoding="async" />
    <div className="hero-overlay" data-testid="hero-content">
      <div className="hero-kicker" data-testid="hero-kicker"><Sparkles size={16} /> {renderRichText(settings?.hero_kicker || "Rudralife Sacred Collection")}</div>
      <h1 data-testid="hero-title"><span>{renderRichText(settings?.hero_title_line_1 || "Higher Mukhi of")}</span><span>{renderRichText(settings?.hero_title_line_2 || "Rudralife")}</span><span>{renderRichText(settings?.hero_title_line_3 || "Rare Collection")}</span></h1>
      <p data-testid="hero-subtitle">{renderRichText(settings?.hero_subtitle || "From 21 Mukhi to 29 Mukhi — premium, guided sacred beads.")}</p>
    </div>
  </section>
);

const ProductSection = ({ product, index, settings }) => {
  const imageFirst = product.alignment === "image-left";
  const [activeIndex, setActiveIndex] = useState(0);
  const isMala = isMalaProduct(product);
  const primaryMalaOption = isMala ? product.variants?.[0] : null;
  const activeOption = !isMala && product.variants?.length ? product.variants[activeIndex] : primaryMalaOption;
  const variantImages = getVariantImages(activeOption);
  const displayImages = variantImages.length > 1 ? variantImages : [...variantImages, product.image_url].filter(Boolean);
  const displayImage = displayImages[0] || activeOption?.image_url || product.image_url;
  const displayTitle = activeOption ? activeOption.title : product.subtitle;
  const displaySummary = activeOption?.short_content || product.summary;
  const displayPoints = activeOption?.bullet_points?.length ? activeOption.bullet_points : renderPointLines(displaySummary);
  const displayEyebrow = activeOption?.eyebrow || `Rare Collection ${String(isMala ? index + 1 : activeIndex + 1).padStart(2, "0")}`;
  const productNumber = getProductNumber(product);
  const switchOption = (optionIndex) => {
    setActiveIndex(optionIndex);
  };
  return (
    <section className="product-section" data-testid={`product-section-${product.slug}`}>
      <h2 className="section-title" data-testid={`product-title-${product.slug}`}><ProductTitle product={product} /></h2>
      <div className={`product-row ${!imageFirst ? "reverse" : ""} ${isMala ? "indra-row" : ""}`} data-testid={`product-row-${product.slug}`}>
        <div className="option-visual-shell" key={`${product.slug}-${activeIndex}-image`} data-testid={`option-visual-${product.slug}`}>
          {isMala ? <IndraCarousel product={product} compact /> : <ProductImage src={displayImage} images={displayImages} alt={displayTitle} testId={`product-image-${product.slug}`} />}
          {!isMala && (
            <div className="variant-info-row" data-testid={`variant-info-row-${product.slug}`}>
              <div className="specs-box" data-testid={`variant-specs-${product.slug}`}>• {activeOption?.specs_text || "Size: — / Weight: —"}</div>
              {activeOption?.sold_out && <div className="soldout-box" data-testid={`variant-soldout-${product.slug}`}>SOLD OUT</div>}
            </div>
          )}

        </div>
        <div className="product-copy option-copy-shell" key={`${product.slug}-${activeIndex}-copy`} data-testid={`product-content-${product.slug}`}>
          {isMala ? (
            <>
              <h3 data-testid={`product-subtitle-${product.slug}`}><StyledTextTitle text={displayEyebrow} /></h3>
              <p data-testid={`product-summary-${product.slug}`}>{renderRichText(displayTitle)}</p>
            </>
          ) : (
            <>
              <p className="eyebrow" data-testid={`product-eyebrow-${product.slug}`}>{displayEyebrow}</p>
              <h3 data-testid={`product-subtitle-${product.slug}`}><StyledTextTitle text={displayTitle} /></h3>
              {activeOption?.content_mode === "points" ? (
                <ul className="variant-points" data-testid={`product-points-${product.slug}`}>
                  {displayPoints.map((point, pointIndex) => <li key={`${point}-${pointIndex}`}>{renderRichText(point)}</li>)}
                </ul>
              ) : (
                <p data-testid={`product-summary-${product.slug}`}>{renderRichText(displaySummary)}</p>
              )}
            </>
          )}
          {isMala ? (
            <Link className="see-more" data-testid={`see-more-button-${product.slug}`} to={`/collection/${product.slug}`}>
              <span className="gold-line" /> See More <ArrowRight size={18} />
            </Link>
          ) : (
            product.variants?.length > 1 && (
              <div className="option-buttons" data-testid={`option-buttons-${product.slug}`}>
                {product.variants.map((variant, optionIndex) => (
                  <button key={variant.id || variant.title} className={activeIndex === optionIndex ? "active" : ""} data-testid={`option-button-${product.slug}-${optionIndex}`} onClick={() => switchOption(optionIndex)}>
                    {variant.button_label || variant.title || `${productNumber} #${optionIndex + 1}`}
                  </button>
                ))}
              </div>
            )
          )}
        </div>
      </div>
    </section>
  );
};

const IndraCarousel = ({ product, compact = false }) => {
  const slides = product.variants?.length ? product.variants : [{ title: product.title, image_url: product.image_url, short_content: product.summary, image_urls: [product.image_url] }];
  const slideImages = slides.map((slide) => getVariantImages(slide)[0] || slide.image_url).filter(Boolean);
  const [slideIndex, setSlideIndex] = useState(0);
  useEffect(() => {
    const timer = setInterval(() => setSlideIndex((current) => (current + 1) % Math.max(slideImages.length, 1)), 3000);
    return () => clearInterval(timer);
  }, [slideImages.length]);
  const go = (direction, event) => {
    event?.preventDefault();
    event?.stopPropagation();
    setSlideIndex((current) => (current + direction + Math.max(slideImages.length, 1)) % Math.max(slideImages.length, 1));
  };
  const activeImage = slideImages[slideIndex % Math.max(slideImages.length, 1)] || product.image_url;
  const activeTitle = slides[slideIndex % Math.max(slides.length, 1)]?.title || product.title;
  return (
    <div className={`indra-carousel ${compact ? "compact-carousel" : ""}`} data-testid="indra-carousel">
      <button type="button" className="carousel-arrow left" data-testid="indra-carousel-prev" onClick={(event) => go(-1, event)} aria-label="Previous image"><ChevronLeft size={24} /></button>
      <img src={activeImage} alt={activeTitle} data-testid="indra-carousel-image" loading="lazy" decoding="async" />
      <button type="button" className="carousel-arrow right" data-testid="indra-carousel-next" onClick={(event) => go(1, event)} aria-label="Next image"><ChevronRight size={24} /></button>
      <div className="carousel-caption" data-testid="indra-carousel-caption">{activeTitle}</div>
    </div>
  );
};

const ProductDetailPage = () => {
  const { slug } = useParams();
  const { data: site } = useSWR(`${API}/site`, fetcher);
  const [inquiryProduct, setInquiryProduct] = useState(null);
  const product = site?.products?.find((item) => item.slug === slug);

  if (!site) return <LoadingState />;
  if (!product) {
    return (
      <div className="detail-page not-found" data-testid="product-not-found">
        <Link className="back-home" data-testid="not-found-home-button" to="/"><ChevronLeft size={18} /> Home</Link>
        <h1 data-testid="not-found-title">Product not found</h1>
      </div>
    );
  }

  return (
    <div className="page detail-page" data-testid={`detail-page-${product.slug}`}>
      <section className="detail-hero" data-testid="detail-hero">
        <img src={site.settings?.banner_url} alt="Rudralife detail background" data-testid="detail-hero-banner" />
        <div className="detail-nav" data-testid="detail-nav">
          <Link className="back-home" data-testid="detail-home-back-button" to="/"><ChevronLeft size={18} /> Home</Link>
          <img src={site.settings?.logo_url} alt="Rudralife" data-testid="detail-logo" />
        </div>
        <div className="detail-hero-copy" data-testid="detail-hero-copy">
          <p className="eyebrow" data-testid="detail-eyebrow">Rudralife Rare Collection</p>
          <h1 data-testid="detail-title-main">{product.title}</h1>
          <p data-testid="detail-subtitle-main">{product.subtitle}</p>
        </div>
      </section>

      <main className="detail-content-wrap" data-testid="detail-content-wrap">
        <div className="detail-grid detail-main-grid" data-testid={`detail-grid-${product.slug}`}>
          {isMalaProduct(product) ? <IndraCarousel product={product} /> : <ProductImage src={product.image_url} alt={`${product.title} detail`} testId={`detail-image-${product.slug}`} />}
          <div className="detail-copy" data-testid={`detail-content-${product.slug}`}>
            <p className="eyebrow" data-testid={`detail-certified-${product.slug}`}>{renderRichText(product.detail_badge || "Lab-Certified • Expert Guided • Rare Selection")}</p>
            <h2 data-testid={`detail-heading-${product.slug}`}>About {product.title}</h2>
            <p data-testid={`detail-full-content-${product.slug}`}>{renderRichText(product.full_content)}</p>
            <div className="deity-card" data-testid={`detail-deity-card-${product.slug}`}>
              <h3 data-testid={`detail-deity-title-${product.slug}`}>{renderRichText(product.deity_title || "Sacred Association")}</h3>
              <p data-testid={`detail-deity-content-${product.slug}`}>{renderRichText(product.deity_content)}</p>
            </div>
            {product.benefits?.length > 0 && (
              <div className="benefits-card" data-testid={`detail-benefits-card-${product.slug}`}>
                <h3 data-testid={`detail-benefits-title-${product.slug}`}>Key Benefits</h3>
                <ul data-testid={`detail-benefits-list-${product.slug}`}>
                  {product.benefits.map((benefit, index) => <li key={benefit} data-testid={`detail-benefit-${product.slug}-${index}`}>{renderRichText(benefit)}</li>)}
                </ul>
              </div>
            )}
          </div>
        </div>
        {product.show_variants && product.variants?.length > 0 && (
          <div className="variant-grid detail-variant-grid" data-testid={`variant-grid-${product.slug}`}>
            {product.variants.map((variant, variantIndex) => (
              <button className="variant-card" key={variant.id || variant.title} data-testid={`variant-card-${product.slug}-${variantIndex}`} onClick={() => setInquiryProduct({ ...product, title: variant.title })}>
                <ProductImage src={variant.image_url} images={getVariantImages(variant)} alt={variant.title} testId={`variant-image-${product.slug}-${variantIndex}`} compact />
                <div data-testid={`variant-content-${product.slug}-${variantIndex}`}>
                  <h4 data-testid={`variant-title-${product.slug}-${variantIndex}`}>{variant.title}</h4>
                  <p data-testid={`variant-summary-${product.slug}-${variantIndex}`}>{variant.short_content}</p>
                </div>
              </button>
            ))}
          </div>
        )}
      </main>
      <Footer settings={site.settings} />
      {/* <a className="floating-whatsapp" data-testid="floating-whatsapp-button" href={whatsappLink(site.settings?.whatsapp_number)} target="_blank" rel="noreferrer">☘ WhatsApp</a> */}
      <InquiryModal product={inquiryProduct} settings={site.settings} onClose={() => setInquiryProduct(null)} />
    </div>
  );
};

const Footer = ({ settings }) => (
  <footer id="footer" className="footer" data-testid="site-footer">
    <div className="footer-grid" data-testid="footer-grid">
      <div data-testid="footer-brand-block">
        <img src={settings?.logo_url} alt="Rudralife" className="footer-logo" data-testid="footer-logo" />
        <p data-testid="footer-description">Authentic Rudraksha guidance, premium rare collection and personalised recommendation support.</p>
      </div>
      <div data-testid="footer-contact-block">
        <h3 data-testid="footer-contact-title">Contact</h3>
        <p data-testid="footer-address">{settings?.footer_address}</p>
        <p data-testid="footer-timing">{settings?.footer_timing}</p>
        <p data-testid="footer-phone"><Phone size={16} /> {settings?.telephone}</p>
        <p data-testid="footer-email"><Mail size={16} /> {settings?.email}</p>
        <a href={settings?.website} target="_blank" rel="noreferrer" data-testid="footer-website-link"><Globe2 size={16} /> {settings?.website}</a>
      </div>
      <div data-testid="footer-social-block">
        <h3 data-testid="footer-social-title">Social</h3>
        <div className="socials" data-testid="footer-social-links">
          <a href={settings?.facebook} data-testid="footer-facebook-link" target="_blank" rel="noreferrer"><Facebook size={19} /></a>
          <a href={settings?.linkedin} data-testid="footer-linkedin-link" target="_blank" rel="noreferrer"><Linkedin size={19} /></a>
          <a href={settings?.youtube} data-testid="footer-youtube-link" target="_blank" rel="noreferrer"><Youtube size={19} /></a>
          <a href={settings?.instagram} data-testid="footer-instagram-link" target="_blank" rel="noreferrer"><Instagram size={19} /></a>
        </div>
        {/* <a className="footer-whatsapp" data-testid="footer-whatsapp-button" href={whatsappLink(settings?.whatsapp_number)} target="_blank" rel="noreferrer">WhatsApp Contact</a> */}
      </div>
    </div>
  </footer>
);

const Home = () => {
  const { data: site } = useSWR(`${API}/site`, fetcher);
  const [inquiryProduct, setInquiryProduct] = useState(null);

  useEffect(() => {
    const handler = (event) => setInquiryProduct(event.detail || { title: "Selected bead" });
    window.addEventListener("open-inquiry", handler);
    return () => window.removeEventListener("open-inquiry", handler);
  }, []);

  if (!site) return <LoadingState />;

  return (
    <div className="page" data-testid="landing-page">
      <Header settings={site.settings} />
      <Hero settings={site.settings} />
      <main id="collection" className="collection" data-testid="collection-main">
        <div className="intro" data-testid="collection-intro">
          <p className="eyebrow" data-testid="collection-eyebrow">{renderRichText(site.settings?.collection_eyebrow || "Sacred • Premium • Rare")}</p>
          <h2 data-testid="collection-title"><span>{renderRichText(site.settings?.collection_title_line_1 || "Higher Mukhi of Rudralife")}</span><span>{renderRichText(site.settings?.collection_title_line_2 || "Rare Collection")}</span></h2>
          <p data-testid="collection-description">{renderRichText(site.settings?.collection_intro || "Each product opens into a dedicated detail page with a complete description, sacred association, benefits, inner product options and inquiry guidance.")}</p>
        </div>
        {site.products.map((product, index) => (
          <ProductSection key={product.slug} product={product} index={index} settings={site.settings} />
        ))}
      </main>
      <Footer settings={site.settings} />
      {/* <a className="floating-whatsapp" data-testid="floating-whatsapp-button" href={whatsappLink(site.settings?.whatsapp_number)} target="_blank" rel="noreferrer">☘ WhatsApp</a> */}
      <InquiryModal product={inquiryProduct} settings={site.settings} onClose={() => setInquiryProduct(null)} />
    </div>
  );
};

const emptyVariant = () => ({ id: crypto.randomUUID(), title: "", button_label: "", image_url: "", image_urls: ["", ""], short_content: "", eyebrow: "", specs_text: "Height: — | Dia: — | MM: —", sold_out: false, content_mode: "paragraph", bullet_points: [] });

const toAbsoluteUrl = (url) => url?.startsWith("/api/") ? `${BACKEND_URL}${url}` : url;

const AdminPage = () => {
  const navigate = useNavigate();
  const [token, setToken] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const { data: site, mutate } = useSWR(`${API}/site`, fetcher, {
    revalidateOnFocus: false,
    revalidateOnReconnect: false,
    revalidateIfStale: false,
    dedupingInterval: 60000,
  });
  const [selectedSlug, setSelectedSlug] = useState("");
  const [message, setMessage] = useState("");

  const headers = useMemo(() => ({ Authorization: `Bearer ${token}` }), [token]);
  const isLoggedIn = Boolean(token);

  const updateVariantImageUrl = (variantIndex, imageIndex, value) => {
    const variant = selectedProduct.variants?.[variantIndex] || emptyVariant();
    const imageUrls = [...(variant.image_urls?.length ? variant.image_urls : [variant.image_url || "", ""] )];
    while (imageUrls.length <= imageIndex) imageUrls.push("");
    imageUrls[imageIndex] = value;
    const nextVariant = { ...variant, image_urls: imageUrls, image_url: imageUrls[0] || variant.image_url || "" };
    const variants = [...(selectedProduct.variants || [])];
    variants[variantIndex] = nextVariant;
    updateSelected("variants", variants);
  };

  const persistProduct = async (productToSave, successMessage) => {
    const payload = {
      title: productToSave.title,
      subtitle: productToSave.subtitle,
      image_url: productToSave.image_url,
      summary: productToSave.summary,
      full_content: productToSave.full_content,
      deity_title: productToSave.deity_title || "Sacred Association",
      deity_content: productToSave.deity_content || "",
      detail_badge: productToSave.detail_badge || "Lab-Certified • Expert Guided • Rare Selection",
      benefits: productToSave.benefits || [],
      alignment: productToSave.alignment,
      show_variants: productToSave.show_variants,
      variants: productToSave.variants || [],
    };
    await axios.put(`${API}/admin/products/${productToSave.slug}`, payload, { headers });
    setMessage(successMessage || `${productToSave.title} saved successfully.`);
    await mutate();
    setSelectedSlug(productToSave.slug);
  };

  const selectedProduct = site?.products?.find((item) => item.slug === selectedSlug) || site?.products?.[0];

  const login = async (event) => {
    event.preventDefault();
    try {
      const response = await axios.post(`${API}/admin/login`, { email, password });
      setToken(response.data.token);
      setMessage("Admin login successful.");
    } catch (error) {
      setMessage("Login failed. Please check email and password.");
    }
  };

  const saveVariantImageUrl = async (variantIndex, imageIndex, value) => {
    const variant = selectedProduct.variants?.[variantIndex] || emptyVariant();
    const imageUrls = [...(variant.image_urls?.length ? variant.image_urls : [variant.image_url || "", ""] )];
    while (imageUrls.length <= imageIndex) imageUrls.push("");
    imageUrls[imageIndex] = value;
    const nextVariant = { ...variant, image_urls: imageUrls, image_url: imageUrls[0] || variant.image_url || "" };
    const variants = [...(selectedProduct.variants || [])];
    variants[variantIndex] = nextVariant;
    const updatedProduct = { ...selectedProduct, variants };
    mutate((current) => ({
      ...current,
      products: current.products.map((item) => item.slug === selectedProduct.slug ? updatedProduct : item),
    }), false);
    await persistProduct(updatedProduct, `Image ${imageIndex + 1} uploaded and saved.`);
  };


  const updateSelected = (field, value) => {
    mutate((current) => ({
      ...current,
      products: current.products.map((item) => item.slug === selectedProduct.slug ? { ...item, [field]: value } : item),
    }), false);
  };

  const updateVariant = (variantIndex, field, value) => {
    const variants = [...(selectedProduct.variants || [])];
    variants[variantIndex] = { ...variants[variantIndex], [field]: value };
    updateSelected("variants", variants);
  };

  const removeVariant = (variantIndex) => {
    updateSelected("variants", (selectedProduct.variants || []).filter((_, index) => index !== variantIndex));
  };

  const saveProduct = async () => {
    try {
      await persistProduct(selectedProduct, `${selectedProduct.title} saved successfully.`);
    } catch (error) {
      setMessage("Save failed. Please login as admin first.");
    }
  };

  const saveSettings = async () => {
    try {
      await axios.put(`${API}/admin/settings`, site.settings, { headers });
      setMessage("Settings saved successfully.");
      await mutate();
    } catch (error) {
      setMessage("Settings save failed. Please login as admin first.");
    }
  };

  const logout = () => {
    setToken("");
    setMessage("Logged out.");
  };

  const uploadImage = async (file, onUrl) => {
    if (!file) return;
    try {
      const formData = new FormData();
      formData.append("file", file);
      const response = await axios.post(`${API}/admin/upload`, formData, { headers });
      onUrl(toAbsoluteUrl(response.data.url));
      setMessage("Image uploaded. Click Save to publish changes.");
    } catch (error) {
      setMessage("Image upload failed. Please login first and upload an image file.");
    }
  };

  if (!site) return <LoadingState />;

  if (!isLoggedIn) {
    return (
      <div className="admin-login-page" data-testid="admin-login-page">
        <form className="admin-login-card" data-testid="admin-login-form" onSubmit={login}>
          <ShieldCheck size={34} />
          <h1 data-testid="admin-login-title">Rudralife Backend Login</h1>
          <p data-testid="admin-login-help">Enter ID and password to open the page editor.</p>
          <input data-testid="admin-email-input" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Admin Email" />
          <input data-testid="admin-password-input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Password" />
          <button data-testid="admin-login-button" type="submit"><Menu size={16} /> Login</button>
          {message && <div className="admin-message" data-testid="admin-message">{message}</div>}
        </form>
      </div>
    );
  }

  return (
    <div className="admin-page" data-testid="admin-page">
      <aside className="admin-sidebar" data-testid="admin-sidebar">
        <button className="admin-home" data-testid="admin-preview-button" onClick={() => navigate("/")}><Eye size={17} /> View Landing Page</button>
        <h1 data-testid="admin-title"><ShieldCheck size={24} /> Rudralife Admin</h1>
        <p data-testid="admin-credential-note">Logged in as {email}</p>
        <button className="logout" data-testid="admin-logout-button" onClick={logout}><LogOut size={16} /> Logout</button>
        {message && <div className="admin-message" data-testid="admin-message">{message}</div>}
        <div className="product-list" data-testid="admin-product-list">
          {site.products.map((product) => (
            <button key={product.slug} className={selectedProduct?.slug === product.slug ? "active" : ""} data-testid={`admin-product-tab-${product.slug}`} onClick={() => setSelectedSlug(product.slug)}>
              <Edit3 size={15} /> <span>{product.title}</span>
              <img src={product.image_url} alt="" />
            </button>
          ))}
        </div>
      </aside>

      <main className="admin-editor" data-testid="admin-editor">
        <section className="editor-card image-guide-card" data-testid="image-guide-card">
          <h2 data-testid="image-guide-title">Recommended Image Sizes</h2>
          <p data-testid="image-guide-banner">Banner: 1920 × 1080 px or 1920 × 1200 px, JPG/PNG, keep main subject center-right.</p>
          <p data-testid="image-guide-product">Product photos: 1200 × 900 px or 1600 × 1200 px, JPG/PNG, clean background, bead centered.</p>
          <p data-testid="image-guide-mobile">Mobile safe area: keep important bead/details in the center 70% of the image.</p>
        </section>
        <section className="editor-card" data-testid="settings-editor-card">
          <h2 data-testid="settings-title">Common Settings</h2>
          {[
            ["banner_url", "Banner Image URL"], ["logo_url", "Logo Image URL"], ["hero_kicker", "Hero Small Top Text"], ["hero_title_line_1", "Hero Title Line 1"], ["hero_title_line_2", "Hero Title Line 2"], ["hero_title_line_3", "Hero Title Line 3"], ["hero_subtitle", "Hero Subtitle"], ["collection_eyebrow", "Collection Small Top Text"], ["collection_title_line_1", "Collection Title Line 1"], ["collection_title_line_2", "Collection Title Line 2"], ["collection_intro", "Collection Intro Text"], ["whatsapp_number", "WhatsApp Number"], ["footer_address", "Footer Address"], ["footer_timing", "Office Timing"], ["telephone", "Telephone"], ["email", "Email"], ["website", "Website"], ["facebook", "Facebook"], ["linkedin", "LinkedIn"], ["youtube", "YouTube"], ["instagram", "Instagram"],
          ].map(([field, label]) => (
            <label key={field} data-testid={`settings-label-${field}`}>{label}
              <input data-testid={`settings-input-${field}`} value={site.settings?.[field] || ""} onChange={(e) => mutate((current) => ({ ...current, settings: { ...current.settings, [field]: e.target.value } }), false)} />
              {(field === "banner_url" || field === "logo_url") && <span className="upload-inline" data-testid={`settings-upload-wrapper-${field}`}><Upload size={15} /> Upload from folder<input data-testid={`settings-upload-input-${field}`} type="file" accept="image/*,.heic,.heif,.avif,.webp,.tif,.tiff,.svg" onChange={(e) => uploadImage(e.target.files?.[0], (url) => mutate((current) => ({ ...current, settings: { ...current.settings, [field]: url } }), false))} /></span>}
            </label>
          ))}
          <button className="save-button" data-testid="settings-save-button" onClick={saveSettings}><Save size={17} /> Save Settings</button>
        </section>

        {selectedProduct && (
          <section className="editor-card" data-testid="product-editor-card">
            <h2 data-testid="product-editor-title">Edit {selectedProduct.title}</h2>
            <div className="edit-help" data-testid="product-edit-help">A to Z editable: product name, subtitle/red line, content, rare collection labels, variant names, images, detail content, benefits and layout.</div>
            <label data-testid="product-title-label">Product / Mukhi Name<input data-testid="product-title-input" value={selectedProduct.title} onChange={(e) => updateSelected("title", e.target.value)} /></label>
            <label data-testid="product-subtitle-label">Subtitle / Red Line<input data-testid="product-subtitle-input" value={selectedProduct.subtitle} onChange={(e) => updateSelected("subtitle", e.target.value)} /></label>
            <label data-testid="product-image-label">Image URL<input data-testid="product-image-input" value={selectedProduct.image_url} onChange={(e) => updateSelected("image_url", e.target.value)} /></label>
            <label data-testid="product-image-upload-label">Upload Main Image<input data-testid="product-image-upload-input" type="file" accept="image/*,.heic,.heif,.avif,.webp,.tif,.tiff,.svg" onChange={(e) => uploadImage(e.target.files?.[0], (url) => updateSelected("image_url", url))} /></label>
            <div className="format-help" data-testid="format-help">Color/highlight codes: [red]red text[/red], [gold]gold text[/gold], [bold]bold text[/bold], [mark]highlight[/mark]. Copy-paste friendly.</div>

            <label data-testid="product-summary-label">Short Content<textarea data-testid="product-summary-input" value={selectedProduct.summary} onChange={(e) => updateSelected("summary", e.target.value)} /></label>
            <label data-testid="product-full-content-label">Full Content<textarea data-testid="product-full-content-input" value={selectedProduct.full_content} onChange={(e) => updateSelected("full_content", e.target.value)} /></label>
            <label data-testid="product-deity-title-label">Sacred Association Title<input data-testid="product-deity-title-input" value={selectedProduct.deity_title || ""} onChange={(e) => updateSelected("deity_title", e.target.value)} /></label>
            <label data-testid="product-detail-badge-label">Detail Page Badge Text<input data-testid="product-detail-badge-input" value={selectedProduct.detail_badge || ""} onChange={(e) => updateSelected("detail_badge", e.target.value)} /></label>
            <label data-testid="product-deity-content-label">Sacred Association Content<textarea data-testid="product-deity-content-input" value={selectedProduct.deity_content || ""} onChange={(e) => updateSelected("deity_content", e.target.value)} /></label>
            <label data-testid="product-benefits-label">Benefits (one per line)<textarea data-testid="product-benefits-input" value={(selectedProduct.benefits || []).join("\n")} onChange={(e) => updateSelected("benefits", e.target.value.split("\n").filter(Boolean))} /></label>
            <label data-testid="product-alignment-label">Layout Alignment
              <select data-testid="product-alignment-select" value={selectedProduct.alignment} onChange={(e) => updateSelected("alignment", e.target.value)}>
                <option value="image-left">Photo Left / Content Right</option>
                <option value="image-right">Photo Right / Content Left</option>
              </select>
            </label>
            <label className="check-line" data-testid="product-show-variants-label">
              <input data-testid="product-show-variants-checkbox" type="checkbox" checked={selectedProduct.show_variants} onChange={(e) => updateSelected("show_variants", e.target.checked)} /> Show inner two photos / option carousel
            </label>
            {(selectedProduct.show_variants || isMalaProduct(selectedProduct)) && (
              <div className="variant-editor" data-testid="variant-editor">
                <div className="variant-editor-head" data-testid="variant-editor-head">
                  <h3 data-testid="variant-editor-title">Options / Carousel Images</h3>
                  <button data-testid="variant-add-button" onClick={() => updateSelected("variants", [...(selectedProduct.variants || []), emptyVariant()])}>Add Option</button>
                </div>
                {(selectedProduct.variants || []).map((variant, index) => (
                  <div className="variant-edit-row" key={variant.id || index} data-testid={`variant-edit-row-${index}`}>
                    <input data-testid={`variant-eyebrow-input-${index}`} placeholder={`Rare Collection ${String(index + 1).padStart(2, "0")}`} value={variant.eyebrow || ""} onChange={(e) => updateVariant(index, "eyebrow", e.target.value)} />
                    <input data-testid={`variant-button-label-input-${index}`} placeholder="Button label only (e.g. 21 #1)" value={variant.button_label || ""} onChange={(e) => updateVariant(index, "button_label", e.target.value)} />
                    <input data-testid={`variant-title-input-${index}`} placeholder="Content title under red line (e.g. 21 Mukhi #1)" value={variant.title} onChange={(e) => updateVariant(index, "title", e.target.value)} />
                    <div className="variant-image-pair" data-testid={`variant-image-pair-${index}`}>
                      {[0, 1].map((imageIndex) => {
                        const slotUrl = (variant.image_urls?.length ? variant.image_urls : [variant.image_url || "", ""])[imageIndex] || "";
                        return (
                          <div className="variant-image-slot" key={imageIndex} data-testid={`variant-image-slot-${index}-${imageIndex}`}>
                            <div className="variant-slot-title">Image {imageIndex + 1}</div>
                            {slotUrl ? <img className="variant-slot-preview" src={slotUrl} alt={`${variant.title || "Variant"} image ${imageIndex + 1}`} data-testid={`variant-preview-${index}-${imageIndex}`} /> : <div className="variant-slot-empty" data-testid={`variant-empty-${index}-${imageIndex}`}>Image {imageIndex + 1} Preview</div>}
                            <input data-testid={`variant-image-input-${index}-${imageIndex}`} placeholder={`Image ${imageIndex + 1} URL`} value={slotUrl} onChange={(e) => updateVariantImageUrl(index, imageIndex, e.target.value)} />
                            <label className="mini-upload" data-testid={`variant-upload-label-${index}-${imageIndex}`}><Upload size={15} /> Upload Image {imageIndex + 1}<input data-testid={`variant-upload-input-${index}-${imageIndex}`} type="file" accept="image/*,.heic,.heif,.avif,.webp,.tif,.tiff,.svg" onChange={(e) => uploadImage(e.target.files?.[0], (url) => saveVariantImageUrl(index, imageIndex, url))} /></label>
                          </div>
                        );
                      })}
                    </div>
                    <button className="remove-option" data-testid={`variant-remove-button-${index}`} onClick={() => removeVariant(index)}>Remove Option</button>
                    <textarea data-testid={`variant-content-input-${index}`} placeholder="Paragraph text OR paste one point per line" value={variant.short_content} onChange={(e) => updateVariant(index, "short_content", e.target.value)} />
                    <select data-testid={`variant-content-mode-select-${index}`} value={variant.content_mode || "paragraph"} onChange={(e) => updateVariant(index, "content_mode", e.target.value)}>
                      <option value="paragraph">Paragraph</option>
                      <option value="points">Points / Bullets</option>
                    </select>
                    {variant.content_mode === "points" && <textarea data-testid={`variant-bullet-points-input-${index}`} placeholder="One bullet point per line" value={(variant.bullet_points?.length ? variant.bullet_points : renderPointLines(variant.short_content)).join("\n")} onChange={(e) => updateVariant(index, "bullet_points", renderPointLines(e.target.value))} />}
                    <input data-testid={`variant-specs-input-${index}`} placeholder="Height: 40mm | Dia: 32mm | Bead: 21 Mukhi" value={variant.specs_text || ""} onChange={(e) => updateVariant(index, "specs_text", e.target.value)} />
                    <label className="soldout-toggle" data-testid={`variant-soldout-label-${index}`}><input data-testid={`variant-soldout-input-${index}`} type="checkbox" checked={Boolean(variant.sold_out)} onChange={(e) => updateVariant(index, "sold_out", e.target.checked)} /> Sold Out tag</label>
                  </div>
                ))}
              </div>
            )}
            <button className="save-button" data-testid="product-save-button" onClick={saveProduct}><Save size={17} /> Save Product</button>
          </section>
        )}
      </main>
    </div>
  );
};

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <ScrollToTop />
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/collection/:slug" element={<ProductDetailPage />} />
          <Route path={ADMIN_PATH} element={<AdminPage />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;
