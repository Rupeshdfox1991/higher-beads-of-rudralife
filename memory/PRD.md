# Rudralife Higher Mukhi Rare Collection PRD

## Original Problem Statement
Build a premium Rudralife landing page for Higher Mukhi Rare Collection using uploaded banner and logo. Include 21 Mukhi, Indramala, 22–29 Mukhi with golden borders, red/gold headings, black text, Inquiry Now WhatsApp flow, floating WhatsApp button, brown footer, and backend/admin login to edit photos, content, layout, and settings. Latest change: replace See More with Option A/B/C/D buttons for all products except Indra Mala, add locked admin, image upload from folder plus image URL input, smooth flash transitions, Indra Mala carousel on detail page, new banner image, and modal logo/text update.

## Architecture Decisions
- Stack: React frontend, FastAPI backend, MongoDB database.
- Public landing page uses `/api/site` data.
- Product option data is stored in `products.variants`; for Indra Mala the same field acts as carousel images.
- Hidden locked admin editor uses `/rudralife-backend-control`.
- MongoDB collections: `products`, `settings`, `admins`.
- Image uploads are saved in backend `/uploads` and served via `/api/uploads/{filename}`.

## Implemented
- New uploaded banner is active.
- Hero text changed to two-line title: Higher Mukhi of Rudralife / Rare Collection.
- Public product sections use option buttons instead of See More for 21, 22, 23, 24, 25, 26, 27, 28, 29.
- Counts seeded: 21=4 options, 22=1, 23=2, 24=1, 25=2, 26=1, 27=1, 28=1, 29=1; admin can add/remove more.
- Option buttons smoothly flash/change image and content; Inquiry Now remains below options.
- Indra Mala keeps See More and has detail page with auto carousel every 2 seconds plus left/right arrows.
- Admin is locked until email/password login; editor hidden before login.
- Admin supports image URL fields and folder upload for banner/logo/product/option images.
- Thank You modal now shows Om + Rudralife logo and says “If you like this bead”.
- Mobile viewport verified with no horizontal overflow.

## Image Size Guidance
- Banner: 1920 × 1080 px or 1920 × 1200 px.
- Product photos/options: 1200 × 900 px or 1600 × 1200 px.
- Keep important bead details in center 70% for mobile safety.

## Prioritized Backlog
### P0
- Upload final real photos for each option and Indra Mala carousel.
- Replace draft option text with final Rudralife-approved content.

### P1
- Add lead capture table for Inquiry Now clicks.
- Add password change for admin.

### P2
- Add SEO metadata and schema.
- Add option reordering controls.


## Latest Refinements
- Hero text reduced for premium mobile fit.
- Product mobile order forced to title, image, content/options/inquiry.
- Option click changes Rare Collection number based on selected option.
- Admin login fields are blank and editor remains hidden until password login.
- Admin product list and options now show current image previews.

- Clean product banner restored (no baked website screenshot text), overlay text slimmed, inquiry buttons returned left-aligned, and Indra Mala restored to image-left/content-right behavior on mobile/desktop ordering rules.

- Hero overlay box removed; text restored to reference-style large elegant left overlay, slightly shifted left, with mobile-specific sizing.


- Latest user-requested refinement: replaced hero banner with uploaded clean dark mala banner, kept full-screen banner sizing, repositioned hero copy into the empty area on desktop/mobile, reduced hero headline size/weight, changed hero CTA from Explore Collection to Inquiry Now, removed product-level Inquiry Now buttons, and enhanced thank-you modal with visible WhatsApp number plus direct WhatsApp chat link.

- Refined hero typography to match user-provided example style without copying example text: current Rudralife heading/content remains, with prominent serif styling, gold Rare Collection emphasis, gold Inquiry Now CTA, and centered mobile fit. Header navigation remains unchanged.

- Added Nakshatra Mala after 28 Mukhi with Indra-style See More/detail carousel; Indra Mala now seeds 7 carousel images. Normal product variants now support two images per option and auto-scroll on public cards/detail variant cards. Variant labels changed from Option A/B/C to mukhi-based labels like 21 #1.

- Latest upload/readability refinement: admin variant editor now opens for Nakshatra Mala, image upload accepts common image formats, single-variant products still auto-scroll with two-image fallback, and product copy is tighter/smaller for better readability beside product photos.

- Added full text-edit controls for variant copy: Rare Collection label/eyebrow, variant button/title (e.g. 21 #4), and variant paragraph are now editable and reflected on public cards. Product name, subtitle/red line, content, detail content, deity text, benefits and layout remain editable from admin.

- Split variant button label from content title: buttons can be edited separately from the heading shown above variant content. Admin auto-revalidation is disabled to protect pasted unsaved edits until the user clicks Save. Product title digits use clean numeric styling and variant buttons have premium styling.





