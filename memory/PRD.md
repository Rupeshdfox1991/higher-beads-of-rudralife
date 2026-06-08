# Rudralife Higher Mukhi Rare Collection PRD

## Original Problem Statement
Build a premium Rudralife landing page for Higher Mukhi Rare Collection using uploaded banner and logo. Include 21 Mukhi, Indramala, 22–29 Mukhi in zig-zag sections with golden borders, red/jambli headings, black text, See More expansion, Inquiry Now thank-you WhatsApp flow, floating WhatsApp button, brown footer, and backend/admin login to edit photos, content, layout, and settings.

## Architecture Decisions
- Stack: React frontend, FastAPI backend, MongoDB database.
- Frontend reads API from `REACT_APP_BACKEND_URL` and backend reads MongoDB from `MONGO_URL`.
- MongoDB collections: `products`, `settings`, `admins`.
- JWT admin session with seeded admin account.
- All editable product details and site settings are served from `/api/site`.

## Implemented
- Landing page with uploaded hero banner and logo, premium white/gold/red/brown visual system.
- Product collection: 21 Mukhi, Indramala, 22–29 Mukhi with alternating zig-zag layout.
- See More expansion, full detail content, variant cards for all except Indramala.
- Inquiry Now modal with Namaste/Thank You message, finger prompt, WhatsApp CTA, and floating WhatsApp.
- Brown footer with address, timing, phone, email, website, and social links.
- Admin `/admin` with login and editors for products, images, content, left/right layout, variants, WhatsApp and footer settings.
- Backend APIs tested: site fetch, login, update product, update settings.

## Prioritized Backlog
### P0
- Replace draft higher mukhi copy with final Rudralife-approved spiritual/product descriptions.
- Upload final product-specific photos for 22–29 Mukhi and variant images.

### P1
- Add image upload storage instead of URL-only image fields.
- Add inquiry lead capture history in admin.

### P2
- Add Hindi/English language toggle.
- Add SEO metadata and schema for rare collection products.

## Next Tasks
- Confirm final WhatsApp number, office address and telephone.
- Update each product’s exact diamond/gold/certification details through admin.
