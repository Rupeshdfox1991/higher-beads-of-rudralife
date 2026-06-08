import { useMemo, useState } from "react";
import "@/App.css";
import { BrowserRouter, Routes, Route, Link, useNavigate } from "react-router-dom";
import axios from "axios";
import useSWR from "swr";
import { ArrowRight, ChevronLeft, Edit3, Eye, Facebook, Globe2, Instagram, Linkedin, LogOut, Mail, Menu, Phone, Save, ShieldCheck, Sparkles, Youtube } from "lucide-react";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;
const fetcher = (url) => axios.get(url).then((response) => response.data);

const whatsappLink = (number, text = "Namaste Rudralife, I want guidance for Higher Mukhi Rare Collection.") =>
  `https://wa.me/${String(number || "917208819922").replace(/\D/g, "")}?text=${encodeURIComponent(text)}`;

const LoadingState = () => (
  <div className="loading-state" data-testid="loading-state">
    <div className="loading-bead" />
    <p data-testid="loading-text">Rare Collection तैयार हो रहा है...</p>
  </div>
);

const ProductImage = ({ src, alt, testId, compact = false }) => (
  <div className={`product-image-frame ${compact ? "compact" : ""}`} data-testid={`${testId}-frame`}>
    <img src={src} alt={alt} data-testid={testId} />
  </div>
);

const InquiryModal = ({ product, settings, onClose }) => {
  if (!product) return null;
  return (
    <div className="modal-backdrop" data-testid="thank-you-modal">
      <div className="thank-card" data-testid="thank-you-card">
        <button className="modal-close" data-testid="thank-you-close-button" onClick={onClose}>×</button>
        <div className="om-mark" data-testid="thank-you-om">ॐ</div>
        <p className="eyebrow" data-testid="thank-you-namaste">Namaste</p>
        <h2 data-testid="thank-you-title">Thank You</h2>
        <p data-testid="thank-you-message">
          आपको <strong>{product.title}</strong> पसंद आया। क्या आप recommendation चाहते हैं या product के बारे में पूछना/खरीदना चाहते हैं?
        </p>
        <div className="pointing" data-testid="whatsapp-finger">👇 WhatsApp button पर tap करें</div>
        <a className="whatsapp-cta" data-testid="thank-you-whatsapp-button" href={whatsappLink(settings?.whatsapp_number, `Namaste Rudralife, I like ${product.title}. Please guide me.`)} target="_blank" rel="noreferrer">
          WhatsApp पर Recommender से बात करें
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
      <Link to="/admin" data-testid="nav-admin-link">Admin</Link>
    </nav>
    <a className="header-whatsapp" data-testid="header-whatsapp-button" href={whatsappLink(settings?.whatsapp_number)} target="_blank" rel="noreferrer">WhatsApp</a>
  </header>
);

const Hero = ({ settings }) => (
  <section className="hero" data-testid="hero-section">
    <img src={settings?.banner_url} alt="Rudralife Higher Mukhi Rare Collection" data-testid="hero-banner-image" />
    <div className="hero-overlay" data-testid="hero-content">
      <div className="hero-kicker" data-testid="hero-kicker"><Sparkles size={18} /> Higher Mukhi Rare Collection</div>
      <h1 data-testid="hero-title">Rudralife Rare Collection</h1>
      <p data-testid="hero-subtitle">21 Mukhi से 29 Mukhi तक — premium, guided और enquiry-focused sacred collection.</p>
      <a href="#collection" className="hero-button" data-testid="hero-collection-button">Explore Collection <ArrowRight size={18} /></a>
    </div>
  </section>
);

const ProductSection = ({ product, index, activeSlug, setActiveSlug, openInquiry }) => {
  const expanded = activeSlug === product.slug;
  const imageFirst = product.alignment === "image-left";
  return (
    <section className={`product-section ${expanded ? "expanded" : ""}`} data-testid={`product-section-${product.slug}`}>
      <h2 className="section-title" data-testid={`product-title-${product.slug}`}>{product.title}</h2>
      <div className={`product-row ${!imageFirst ? "reverse" : ""}`} data-testid={`product-row-${product.slug}`}>
        <ProductImage src={product.image_url} alt={product.title} testId={`product-image-${product.slug}`} />
        <div className="product-copy" data-testid={`product-content-${product.slug}`}>
          <p className="eyebrow" data-testid={`product-eyebrow-${product.slug}`}>Rare Collection 0{index + 1}</p>
          <h3 data-testid={`product-subtitle-${product.slug}`}>{product.subtitle}</h3>
          <p data-testid={`product-summary-${product.slug}`}>{product.summary}</p>
          <button className="see-more" data-testid={`see-more-button-${product.slug}`} onClick={() => setActiveSlug(expanded ? "" : product.slug)}>
            <span className="gold-line" /> See More <ArrowRight size={18} />
          </button>
        </div>
      </div>

      {expanded && (
        <div className="detail-panel" data-testid={`product-detail-${product.slug}`}>
          <button className="back-link" data-testid={`detail-close-button-${product.slug}`} onClick={() => setActiveSlug("")}><ChevronLeft size={18} /> Back to Collection</button>
          <div className="detail-grid" data-testid={`detail-grid-${product.slug}`}>
            <ProductImage src={product.image_url} alt={`${product.title} detail`} testId={`detail-image-${product.slug}`} />
            <div className="detail-copy" data-testid={`detail-content-${product.slug}`}>
              <p className="eyebrow" data-testid={`detail-eyebrow-${product.slug}`}>Lab-Certified • Expert Guided • Rare Selection</p>
              <h2 data-testid={`detail-title-${product.slug}`}>{product.title}</h2>
              <p data-testid={`detail-full-content-${product.slug}`}>{product.full_content}</p>
              <button className="inquiry-button" data-testid={`inquiry-button-${product.slug}`} onClick={() => openInquiry(product)}>Inquiry Now</button>
            </div>
          </div>
          {product.show_variants && product.variants?.length > 0 && (
            <div className="variant-grid" data-testid={`variant-grid-${product.slug}`}>
              {product.variants.map((variant, variantIndex) => (
                <button className="variant-card" key={variant.id || variant.title} data-testid={`variant-card-${product.slug}-${variantIndex}`} onClick={() => openInquiry({ ...product, title: variant.title })}>
                  <ProductImage src={variant.image_url} alt={variant.title} testId={`variant-image-${product.slug}-${variantIndex}`} compact />
                  <div data-testid={`variant-content-${product.slug}-${variantIndex}`}>
                    <h4 data-testid={`variant-title-${product.slug}-${variantIndex}`}>{variant.title}</h4>
                    <p data-testid={`variant-summary-${product.slug}-${variantIndex}`}>{variant.short_content}</p>
                  </div>
                </button>
              ))}
            </div>
          )}
        </div>
      )}
    </section>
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
        <a className="footer-whatsapp" data-testid="footer-whatsapp-button" href={whatsappLink(settings?.whatsapp_number)} target="_blank" rel="noreferrer">WhatsApp Contact</a>
      </div>
    </div>
  </footer>
);

const Home = () => {
  const { data: site } = useSWR(`${API}/site`, fetcher);
  const [activeSlug, setActiveSlug] = useState("");
  const [inquiryProduct, setInquiryProduct] = useState(null);

  if (!site) return <LoadingState />;

  return (
    <div className="page" data-testid="landing-page">
      <Header settings={site.settings} />
      <Hero settings={site.settings} />
      <main id="collection" className="collection" data-testid="collection-main">
        <div className="intro" data-testid="collection-intro">
          <p className="eyebrow" data-testid="collection-eyebrow">Sacred • Premium • Rare</p>
          <h2 data-testid="collection-title">Higher Mukhi of Rudralife Rare Collection</h2>
          <p data-testid="collection-description">हर product में golden border, detailed content, Inquiry Now और WhatsApp guided recommendation flow दिया गया है.</p>
        </div>
        {site.products.map((product, index) => (
          <ProductSection key={product.slug} product={product} index={index} activeSlug={activeSlug} setActiveSlug={setActiveSlug} openInquiry={setInquiryProduct} />
        ))}
      </main>
      <Footer settings={site.settings} />
      <a className="floating-whatsapp" data-testid="floating-whatsapp-button" href={whatsappLink(site.settings?.whatsapp_number)} target="_blank" rel="noreferrer">☘ WhatsApp</a>
      <InquiryModal product={inquiryProduct} settings={site.settings} onClose={() => setInquiryProduct(null)} />
    </div>
  );
};

const emptyVariant = () => ({ id: crypto.randomUUID(), title: "", image_url: "", short_content: "" });

const AdminPage = () => {
  const navigate = useNavigate();
  const [token, setToken] = useState(localStorage.getItem("rudralife_admin_token") || "");
  const [email, setEmail] = useState("admin@rudralife.com");
  const [password, setPassword] = useState("Rudra@12345");
  const { data: site, mutate } = useSWR(`${API}/site`, fetcher);
  const [selectedSlug, setSelectedSlug] = useState("");
  const [message, setMessage] = useState("");

  const headers = useMemo(() => ({ Authorization: `Bearer ${token}` }), [token]);
  const selectedProduct = site?.products?.find((item) => item.slug === selectedSlug) || site?.products?.[0];

  const login = async (event) => {
    event.preventDefault();
    try {
      const response = await axios.post(`${API}/admin/login`, { email, password });
      localStorage.setItem("rudralife_admin_token", response.data.token);
      setToken(response.data.token);
      setMessage("Admin login successful.");
    } catch (error) {
      setMessage("Login failed. Email/password check करें.");
    }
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

  const saveProduct = async () => {
    try {
      const payload = {
        title: selectedProduct.title,
        subtitle: selectedProduct.subtitle,
        image_url: selectedProduct.image_url,
        summary: selectedProduct.summary,
        full_content: selectedProduct.full_content,
        alignment: selectedProduct.alignment,
        show_variants: selectedProduct.show_variants,
        variants: selectedProduct.variants || [],
      };
      await axios.put(`${API}/admin/products/${selectedProduct.slug}`, payload, { headers });
      setMessage(`${selectedProduct.title} saved successfully.`);
      await mutate();
      setSelectedSlug(selectedProduct.slug);
    } catch (error) {
      setMessage("Save failed. पहले admin login करें.");
    }
  };

  const saveSettings = async () => {
    try {
      await axios.put(`${API}/admin/settings`, site.settings, { headers });
      setMessage("Settings saved successfully.");
      await mutate();
    } catch (error) {
      setMessage("Settings save failed. पहले admin login करें.");
    }
  };

  const logout = () => {
    localStorage.removeItem("rudralife_admin_token");
    setToken("");
    setMessage("Logged out.");
  };

  if (!site) return <LoadingState />;

  return (
    <div className="admin-page" data-testid="admin-page">
      <aside className="admin-sidebar" data-testid="admin-sidebar">
        <button className="admin-home" data-testid="admin-preview-button" onClick={() => navigate("/")}><Eye size={17} /> View Landing Page</button>
        <h1 data-testid="admin-title"><ShieldCheck size={24} /> Rudralife Admin</h1>
        <p data-testid="admin-credential-note">Demo ID: admin@rudralife.com / Rudra@12345</p>
        <form className="login-box" data-testid="admin-login-form" onSubmit={login}>
          <input data-testid="admin-email-input" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="Admin Email" />
          <input data-testid="admin-password-input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="Password" />
          <button data-testid="admin-login-button" type="submit"><Menu size={16} /> Login</button>
        </form>
        <button className="logout" data-testid="admin-logout-button" onClick={logout}><LogOut size={16} /> Logout</button>
        {message && <div className="admin-message" data-testid="admin-message">{message}</div>}
        <div className="product-list" data-testid="admin-product-list">
          {site.products.map((product) => (
            <button key={product.slug} className={selectedProduct?.slug === product.slug ? "active" : ""} data-testid={`admin-product-tab-${product.slug}`} onClick={() => setSelectedSlug(product.slug)}>
              <Edit3 size={15} /> {product.title}
            </button>
          ))}
        </div>
      </aside>

      <main className="admin-editor" data-testid="admin-editor">
        <section className="editor-card" data-testid="settings-editor-card">
          <h2 data-testid="settings-title">Common Settings</h2>
          {[
            ["banner_url", "Banner Image URL"], ["logo_url", "Logo Image URL"], ["whatsapp_number", "WhatsApp Number"], ["footer_address", "Footer Address"], ["footer_timing", "Office Timing"], ["telephone", "Telephone"], ["email", "Email"], ["website", "Website"], ["facebook", "Facebook"], ["linkedin", "LinkedIn"], ["youtube", "YouTube"], ["instagram", "Instagram"],
          ].map(([field, label]) => (
            <label key={field} data-testid={`settings-label-${field}`}>{label}
              <input data-testid={`settings-input-${field}`} value={site.settings?.[field] || ""} onChange={(e) => mutate((current) => ({ ...current, settings: { ...current.settings, [field]: e.target.value } }), false)} />
            </label>
          ))}
          <button className="save-button" data-testid="settings-save-button" onClick={saveSettings}><Save size={17} /> Save Settings</button>
        </section>

        {selectedProduct && (
          <section className="editor-card" data-testid="product-editor-card">
            <h2 data-testid="product-editor-title">Edit {selectedProduct.title}</h2>
            <label data-testid="product-title-label">Title<input data-testid="product-title-input" value={selectedProduct.title} onChange={(e) => updateSelected("title", e.target.value)} /></label>
            <label data-testid="product-subtitle-label">Subtitle<input data-testid="product-subtitle-input" value={selectedProduct.subtitle} onChange={(e) => updateSelected("subtitle", e.target.value)} /></label>
            <label data-testid="product-image-label">Image URL<input data-testid="product-image-input" value={selectedProduct.image_url} onChange={(e) => updateSelected("image_url", e.target.value)} /></label>
            <label data-testid="product-summary-label">Short Content<textarea data-testid="product-summary-input" value={selectedProduct.summary} onChange={(e) => updateSelected("summary", e.target.value)} /></label>
            <label data-testid="product-full-content-label">Full Content<textarea data-testid="product-full-content-input" value={selectedProduct.full_content} onChange={(e) => updateSelected("full_content", e.target.value)} /></label>
            <label data-testid="product-alignment-label">Layout Alignment
              <select data-testid="product-alignment-select" value={selectedProduct.alignment} onChange={(e) => updateSelected("alignment", e.target.value)}>
                <option value="image-left">Photo Left / Content Right</option>
                <option value="image-right">Photo Right / Content Left</option>
              </select>
            </label>
            <label className="check-line" data-testid="product-show-variants-label">
              <input data-testid="product-show-variants-checkbox" type="checkbox" checked={selectedProduct.show_variants} onChange={(e) => updateSelected("show_variants", e.target.checked)} /> Show inner two photos
            </label>
            {selectedProduct.show_variants && (
              <div className="variant-editor" data-testid="variant-editor">
                <div className="variant-editor-head" data-testid="variant-editor-head">
                  <h3 data-testid="variant-editor-title">Inner Photos</h3>
                  <button data-testid="variant-add-button" onClick={() => updateSelected("variants", [...(selectedProduct.variants || []), emptyVariant()])}>Add Photo</button>
                </div>
                {(selectedProduct.variants || []).map((variant, index) => (
                  <div className="variant-edit-row" key={variant.id || index} data-testid={`variant-edit-row-${index}`}>
                    <input data-testid={`variant-title-input-${index}`} placeholder="Variant title" value={variant.title} onChange={(e) => updateVariant(index, "title", e.target.value)} />
                    <input data-testid={`variant-image-input-${index}`} placeholder="Image URL" value={variant.image_url} onChange={(e) => updateVariant(index, "image_url", e.target.value)} />
                    <textarea data-testid={`variant-content-input-${index}`} placeholder="Short content" value={variant.short_content} onChange={(e) => updateVariant(index, "short_content", e.target.value)} />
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
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/admin" element={<AdminPage />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;
