# Rudralife Higher Mukhi Rare Collection PRD

## Original Problem Statement
Build a premium Rudralife landing page for Higher Mukhi Rare Collection using uploaded banner and logo. Include 21 Mukhi, Indramala, 22–29 Mukhi in zig-zag sections with golden borders, red/jambli headings, black text, See More flow, Inquiry Now thank-you WhatsApp flow, floating WhatsApp button, brown footer, and backend/admin login to edit photos, content, layout, and settings. Later update requested: make whole page English, remove brown/blur header bar, remove top WhatsApp, hide Admin from public navigation, open product details on dedicated inside pages with Home back arrow, add more content including god/sacred association and benefits.

## Architecture Decisions
- Stack: React frontend, FastAPI backend, MongoDB database.
- Public landing page uses `/api/site` data.
- Dedicated product pages use `/collection/:slug`.
- Hidden admin editor uses `/rudralife-backend-control`.
- MongoDB collections: `products`, `settings`, `admins`.
- JWT admin session with seeded admin account.

## Implemented
- Hero banner adjusted to full viewport height on desktop/mobile so the lower white gap is removed; mobile viewport verified with no horizontal overflow.
- Fully English public landing page with uploaded hero banner/logo, transparent overlay navigation, no top WhatsApp, no visible admin link.
- Product listing: 21 Mukhi, Indramala, 22–29 Mukhi with alternating zig-zag layout and See More links.
- Dedicated product detail pages with Home back arrow, full content, sacred association/god paragraph, benefits list, Inquiry Now, and two variant cards for all except Indramala.
- Thank You modal and floating bottom-right WhatsApp remain active.
- Brown footer with contact details and social links.
- Admin editor at `/rudralife-backend-control` with login and editors for products, images, content, deity/sacred association, benefits, left/right layout, variants, WhatsApp and footer settings.

## Prioritized Backlog
### P0
- Replace draft higher mukhi copy with final Rudralife-approved descriptions and exact deity/benefit language.
- Upload final product-specific photos for 22–29 Mukhi and variant images.

### P1
- Add image upload storage instead of URL-only image fields.
- Add inquiry lead capture history in admin.

### P2
- Add SEO metadata and schema for rare collection products.
- Add private admin password change feature.

## Next Tasks
- Confirm final WhatsApp number, office address and telephone.
- Update each product’s exact diamond/gold/certification details through admin.
