#!/usr/bin/env python3
"""Builds the separate SEO pages (web-development.html, it-support.html, ...) from index.html.

index.html stays the single source of design, header, footer, modals and scripts.
Each page gets its own title, description, canonical URL, H1, breadcrumbs, structured
data and FAQs, plus the homepage sections that belong to it.

Run after changing index.html:  python3 tools/build_pages.py
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://axeconnect.co.za/'
SRC = (ROOT / 'index.html').read_text(encoding='utf-8')


def section(marker):
    """Return a homepage <section> by its opening tag text, e.g. 'id="system"'."""
    start = SRC.index('<section ' + marker)
    end = SRC.index('</section>', start) + len('</section>')
    return SRC[start:end]


def faq_block(items, eyebrow, title):
    rows = []
    for i, (q, a) in enumerate(items):
        rows.append(
            f'      <details class="faq-item"{" open" if i == 0 else ""}>\n'
            f'        <summary><h3>{q}</h3><span class="faq-plus" aria-hidden="true"></span></summary>\n'
            f'        <p>{a}</p>\n'
            f'      </details>')
    return (
        '<section class="sec page-faq">\n  <div class="wrap">\n    <div class="sec-head">\n      <div>\n'
        f'        <span class="eyebrow">{eyebrow}</span>\n        <h2>{title}</h2>\n      </div>\n    </div>\n'
        '    <div class="faq-list">\n' + '\n'.join(rows) + '\n    </div>\n  </div>\n</section>')


def see_also(current):
    links = [(p['file'], p['crumb']) for p in PAGES if p['file'] != current]
    items = ''.join(f'<a href="{f}">{c} <svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg></a>' for f, c in links)
    return ('<section class="sec see-more">\n  <div class="wrap">\n    <span class="eyebrow">Explore more</span>\n'
            f'    <div class="see-also">{items}</div>\n  </div>\n</section>')


ARROW = '<svg class="icon" aria-hidden="true"><use href="#i-arrow"/></svg>'
PHONE = '<svg class="icon" aria-hidden="true"><use href="#i-phone"/></svg>'


def check(t):
    return f'<li><svg class="icon" aria-hidden="true"><use href="#i-check-circle"/></svg>{t}</li>'


def phero(p):
    return f'''<section class="phero">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="./">Home</a><svg class="icon" aria-hidden="true"><use href="#i-chevron-right"/></svg><span aria-current="page">{p["crumb"]}</span></nav>
    <span class="eyebrow">{p["eyebrow"]}</span>
    <h1>{p["h1"]}</h1>
    <p class="phero-lead">{p["lead"]}</p>
    <div class="hero-btns">
      <button type="button" class="btn btn-primary" onclick="{p["cta"]}">{p["cta_label"]} {ARROW}</button>
      <button type="button" class="btn btn-ghost" onclick="openCallModal()">{PHONE} Call or WhatsApp</button>
    </div>
    <ul class="hero-checks">{"".join(check(c) for c in p["checks"])}</ul>
    <aside class="phero-card" aria-label="Contact Axe Connect">
      <span class="pc-k"><i></i>Available 24/7</span>
      <b class="pc-t">Talk to a real person</b>
      <a href="tel:0607950837"><svg class="icon" aria-hidden="true"><use href="#i-phone"/></svg><span><small>Call</small>060 795 0837</span></a>
      <a href="https://wa.me/27607950837" target="_blank" rel="noopener"><svg class="icon" aria-hidden="true"><use href="#i-message-circle"/></svg><span><small>WhatsApp</small>Send us a message</span></a>
      <a href="mailto:info@axeconnect.co.za"><svg class="icon" aria-hidden="true"><use href="#i-mail"/></svg><span><small>Email</small>info@axeconnect.co.za</span></a>
    </aside>
  </div>
</section>'''


SMM = '''<section class="sec smm">
  <div class="wrap">
    <div class="sec-head">
      <div>
        <span class="eyebrow">What's included</span>
        <h2>Your pages, <em>active and on-brand.</em></h2>
      </div>
      <p>We take social media off your plate, so you can focus on running the business while your pages keep working for you.</p>
    </div>
    <div class="smm-grid">
      <div class="smm-card"><svg class="icon" aria-hidden="true"><use href="#i-cal"/></svg><h3>Content planning</h3><p>A monthly plan of posts built around your products, services, specials and seasons.</p></div>
      <div class="smm-card"><svg class="icon" aria-hidden="true"><use href="#i-image"/></svg><h3>Post &amp; graphic design</h3><p>Eye-catching graphics, posters and flyers designed in your brand colours.</p></div>
      <div class="smm-card"><svg class="icon" aria-hidden="true"><use href="#i-edit"/></svg><h3>Captions that sell</h3><p>Clear, friendly captions that speak to your customers and tell them what to do next.</p></div>
      <div class="smm-card"><svg class="icon" aria-hidden="true"><use href="#i-user"/></svg><h3>Page setup &amp; branding</h3><p>Profile picture, cover, bio and contact details set up properly on Facebook and Instagram.</p></div>
      <div class="smm-card"><svg class="icon" aria-hidden="true"><use href="#i-sync"/></svg><h3>Consistent posting</h3><p>Regular posts so customers can see you're active, open and ready for business.</p></div>
      <div class="smm-card"><svg class="icon" aria-hidden="true"><use href="#i-chart"/></svg><h3>Growth</h3><p>The right hashtags, timing and content to grow your pages and get your business seen.</p></div>
    </div>
  </div>
</section>'''

GMARK = SRC[SRC.index('<svg class="gmark"'):SRC.index('</svg>', SRC.index('<svg class="gmark"')) + 6]

CONTACT = f'''<section class="sec contact-ways">
  <div class="wrap">
    <div class="cgrid">
      <a class="ccard" href="tel:0607950837"><svg class="icon" aria-hidden="true"><use href="#i-phone"/></svg><small>Call</small><b>060 795 0837</b><span>Talk to us directly, any time.</span></a>
      <a class="ccard" href="https://wa.me/27607950837" target="_blank" rel="noopener"><svg class="icon" aria-hidden="true"><use href="#i-message-circle"/></svg><small>WhatsApp</small><b>Chat on WhatsApp</b><span>Send a message, photos or a voice note.</span></a>
      <a class="ccard" href="mailto:info@axeconnect.co.za"><svg class="icon" aria-hidden="true"><use href="#i-mail"/></svg><small>Email</small><b>info@axeconnect.co.za</b><span>For quotes, documents and project details.</span></a>
      <button type="button" class="ccard" onclick="openQuoteModal()"><svg class="icon" aria-hidden="true"><use href="#i-clipboard"/></svg><small>Quote</small><b>Request a quote</b><span>Tell us what you need and get a clear price.</span></button>
      <a class="ccard" href="https://g.page/r/CRoZR2mD81AZEAI" target="_blank" rel="noopener">{GMARK}<small>Google</small><b>Business Profile</b><span>Find us on Google Search and Maps.</span></a>
      <div class="ccard"><svg class="icon" aria-hidden="true"><use href="#i-clock"/></svg><small>Hours &amp; area</small><b>Available 24/7</b><span data-for="web">Fully remote, working with clients anywhere.</span><span data-for="it">Pretoria, Gauteng, plus remote support anywhere.</span></div>
    </div>
  </div>
</section>'''

MORE_SHOTS = '''<div class="case-more">
      <figure><img src="portfolio/jmasocha-gallery.webp" srcset="portfolio/jmasocha-gallery-640.webp 640w, portfolio/jmasocha-gallery.webp 1280w" sizes="(max-width: 720px) 92vw, 640px" width="1440" height="900" loading="lazy" decoding="async" alt="J Masocha Photography gallery, grouped by backdrop colour with a timeline"><figcaption><b>Gallery.</b> Photos grouped by backdrop, with filters and a full-screen viewer.</figcaption></figure>
      <figure><img src="portfolio/jmasocha-booking.webp" srcset="portfolio/jmasocha-booking-640.webp 640w, portfolio/jmasocha-booking.webp 1280w" sizes="(max-width: 720px) 92vw, 640px" width="1440" height="900" loading="lazy" decoding="async" alt="J Masocha Photography online booking: choose a session, date and time"><figcaption><b>Online booking.</b> Four steps: session, date and time, details, deposit.</figcaption></figure>
    </div>'''
WORK = section('id="work"').replace('<!--more-shots-->', MORE_SHOTS)

AREAS = ['Pretoria', 'Centurion', 'Midrand', 'Johannesburg', 'Soshanguve', 'Mabopane', 'Ga-Rankuwa', 'Hammanskraal', 'Akasia', 'Pretoria East', 'Mamelodi', 'Atteridgeville']
AREAS_BLOCK = """<section class="sec areas">
  <div class="wrap">
    <div class="sec-head">
      <div>
        <span class="eyebrow">Areas we serve</span>
        <h2>A web designer <em>near you.</em></h2>
      </div>
      <p>We're based in Pretoria and design websites for businesses all over Gauteng. Not nearby? We work remotely with clients anywhere in South Africa.</p>
    </div>
    <ul class="b-tags area-tags">""" + ''.join(f'<li>Web design {a}</li>' for a in AREAS) + """<li>Web design Gauteng</li><li>Web design South Africa</li></ul>
  </div>
</section>"""

PAGES = [
    dict(
        file='web-development.html', crumb='Web Development', nav='services.html', mode='web',
        title='Website Designer Pretoria | Web Design &amp; Development South Africa | Axe Connect',
        desc='Looking for a web designer near you? Axe Connect is a website designer in Pretoria building affordable, mobile-friendly business websites, online stores and web apps for Pretoria, Centurion, Johannesburg and all of South Africa.',
        service='Website design and development', areas=AREAS,
        eyebrow='Website designer in Pretoria',
        h1='Web design in Pretoria, <em>built around your brand.</em>',
        lead='We design and build business websites, online stores, landing pages and web applications for individuals, startups and companies in Pretoria, Centurion, Johannesburg and across South Africa. Every site is built around your brand, your clients and your goals, never a generic template.',
        cta="openQuoteModal('Web Development')", cta_label='Get a website quote',
        checks=['Pretoria-based', 'Mobile-first &amp; SEO-ready', 'Clients across SA'],
        body=['id="web-dev"', AREAS_BLOCK, 'class="sec process"', 'id="hire"', 'id="reviews"'],
        faq=('Web design near you', 'Website design in Pretoria: common questions', [
            ('Are you a web designer near me in Pretoria?', 'Yes. Axe Connect is based in Pretoria, Gauteng. We design websites for businesses in Pretoria, Centurion, Midrand, Soshanguve, Mabopane and Johannesburg, and work remotely with clients anywhere in South Africa.'),
            ('Can we meet in person to plan my website?', 'Yes, if you are in or near Pretoria we can meet. Many clients prefer WhatsApp, phone or a video call, and we keep you updated at every step either way.'),
            ('Do you build websites for small businesses?', 'Yes. Most of our clients are small businesses, startups and individuals: salons, restaurants, photographers, churches, construction companies, shops and more.'),
            ('Do you design online stores and booking websites?', 'Yes. We build e-commerce websites, booking systems with online deposits, and websites with an admin dashboard so you can manage everything yourself.'),
            ('Can you redesign my old website?', 'Yes. We can modernise an existing website so it looks professional, loads fast, works on phones and is easier to find on Google.'),
        ]),
    ),
    dict(
        file='it-support.html', crumb='IT Support', nav='it-support.html', mode='it',
        title='IT Support Pretoria | Laptop &amp; PC Repairs, Remote IT Help | Axe Connect',
        desc='IT support in Pretoria and remote IT help across South Africa. Laptop and PC repairs, virus removal, software installs, email, printers and office networks. Available 24/7.',
        service='IT support and computer repairs', area='Pretoria',
        eyebrow='IT support &amp; repairs',
        h1='IT support &amp; PC repairs <em>in Pretoria.</em>',
        lead='Laptop and desktop repairs, slow computers, viruses, software, email, printers and office networks. On-site help in Pretoria and remote support anywhere, available 24/7 for homes, startups and businesses.',
        cta="openQuoteModal('IT Support &amp; Repairs')", cta_label='Get an IT support quote',
        checks=['On-site in Pretoria', 'Remote support', 'Available 24/7'],
        body=['id="it-support"', 'class="sec process"', 'id="reviews"'],
        faq=('IT support questions', 'IT support in Pretoria: common questions', [
            ('Do you offer on-site IT support in Pretoria?', 'Yes. We come to homes and offices in Pretoria for repairs, setups and troubleshooting, and offer remote support anywhere else.'),
            ('Can you fix my computer remotely?', 'Many software, email, printer and performance problems can be fixed remotely, wherever you are in South Africa. Hardware repairs like screens and batteries are done in person.'),
            ('Is there a diagnosis fee?', 'Yes. A diagnosis fee applies to find out what is wrong. It is non-refundable, but it is credited toward your final bill if you go ahead with the repair.'),
            ('Do you offer monthly IT support for businesses?', 'Yes. Businesses can pay per job or keep their computers, email and network covered with a monthly IT support plan.'),
            ('Do you fix laptops and PCs?', 'Yes: screen and battery replacements, keyboard and trackpad fixes, slow PCs, virus removal, software installs and other hardware repairs.'),
            ('Are you available after hours?', 'Yes. We are available 24/7, so you can reach us whenever something stops working.'),
        ]),
    ),
    dict(
        file='business-systems.html', crumb='Business Systems', nav='services.html', mode='web',
        title='Business Management Systems &amp; Admin Dashboards South Africa | Axe Connect',
        desc='Custom business systems for South African businesses: a customer website plus an admin dashboard for bookings, orders, clients, stock, invoices and reports. One connected, affordable system.',
        service='Custom business management systems',
        eyebrow='Business systems',
        h1='Your website and your dashboard, <em>one system.</em>',
        lead='We build both sides of your business online: the website your customers use to book, buy and enquire, and the admin dashboard your team uses to run orders, clients, stock and invoices. Connected, so everything updates in real time.',
        cta="openQuoteModal('Web Development')", cta_label='Get a system quote',
        checks=['Customer website', 'Admin dashboard', 'Affordable for small business'],
        body=['id="system"', 'class="sec ba"', 'class="aff"', 'class="sec process"', 'id="reviews"'],
        faq=('Business systems', 'Business system questions', [
            ('What is a business management system?', 'It is your customer website and your back-office in one. Customers book, buy or enquire online, and your team manages those bookings, orders, clients, stock and invoices from an admin dashboard.'),
            ('What can the admin dashboard do?', 'It depends on your business: bookings and calendars, orders and payments, client records, stock and inventory, invoices and quotes, and reports that show how the business is doing.'),
            ('Is a custom system affordable for a small business?', 'Yes. We start with the features you need most and add more as you grow, and we recommend an option that fits your budget in the quote.'),
            ('What technology do you build with?', 'We build web applications, back-end systems, APIs and databases using technologies like Java, Spring Boot, SQL and JavaScript.'),
        ]),
    ),
    dict(
        file='online-presence.html', crumb='Online Presence', nav='services.html', mode='web',
        title='Domain Registration, Branding &amp; Google Business Profile Setup | Axe Connect',
        desc='Get your business found online: .co.za domain registration at the best price, logo and branding, Google Business Profile setup, business email and SEO. Done for you by Axe Connect.',
        service='Online presence: domains, branding, Google Business Profile, business email and SEO',
        eyebrow='Online presence',
        h1='Get your business <em>found online.</em>',
        lead='A website is only the start. We register your domain at the best price, build your brand, set up your Google Business Profile and business email, and handle the SEO basics so customers can find, trust and choose you.',
        cta="openQuoteModal('Web Development')", cta_label='Get started',
        checks=['Domain &amp; email', 'Branding', 'Google Business Profile'],
        body=['id="presence"', 'class="sec process"', 'id="reviews"'],
        faq=('Online presence', 'Domains, branding &amp; Google questions', [
            ('Can you register a .co.za domain for me?', 'Yes. We suggest good available names for your business and register the domain at the best price we can find.'),
            ('Can you set up my Google Business Profile?', 'Yes. We create your profile with your services, hours, contact details and photos, and guide you through Google\'s verification so you show up on Google Search and Maps.'),
            ('Can you set up a business email address?', 'Yes, a professional address on your own domain, such as info@yourbusiness.co.za, set up on your phone and computer.'),
            ('Do you design logos and brand kits?', 'Yes. Logos, brand colours and fonts, social media graphics, business cards, posters and flyers, so everything about your business looks consistent.'),
            ('Do you do SEO?', 'Every site we build gets the SEO basics: page titles, descriptions, headings, structured data, a sitemap and Google Search Console set up so people can find you.'),
        ]),
    ),
    dict(
        file='social-media-management.html', crumb='Social Media Management', nav='services.html', mode='web',
        title='Social Media Manager South Africa | Social Media Management for Business | Axe Connect',
        desc='Hire a social media manager in South Africa. Axe Connect plans and creates posts, designs graphics and grows your Facebook and Instagram pages so your business stays active online.',
        service='Social media management',
        eyebrow='Social media management',
        h1='Social media management, <em>done for you.</em>',
        lead='Running a business leaves little time for posting. We plan your content, design on-brand graphics, write captions and keep your Facebook, Instagram and other pages active, so customers can see you are open for business.',
        cta='openSocialEnquiry(event)', cta_label='Ask about social media',
        checks=['Facebook &amp; Instagram', 'On-brand graphics', 'Regular posting'],
        body=[SMM, 'class="sec process"', 'id="reviews"'],
        faq=('Social media', 'Social media management questions', [
            ('Which platforms do you manage?', 'Mainly Facebook and Instagram, and other platforms on request.'),
            ('How much does social media management cost?', 'It depends on how many posts you need each month and how many platforms. Contact us and we will recommend a plan that fits your budget.'),
            ('Do I need to send you photos?', 'Photos of your products, team or work help a lot. Send what you have and we design the rest.'),
            ('Can you manage my social media and build my website?', 'Yes. Doing both means your website, pages and graphics all match your brand.'),
        ]),
    ),
    dict(
        file='portfolio.html', crumb='Portfolio', nav='portfolio.html', mode='web',
        title='Portfolio | Websites &amp; Booking Systems We Built | Axe Connect',
        desc='See websites built by Axe Connect: Zicco Plumbers, J Masocha Photography, POG Advisory, Doxa Beach Hotel, SAGIS Logistics, TP Tshakafa Attorneys, M4 Foundation and Mining CSI. Live sites for real South African businesses.',
        service=None,
        eyebrow='Portfolio',
        h1='Websites that work <em>for real businesses.</em>',
        lead='Every project here is live and in use. We build the website customers see and the tools the owner runs it with, so the business can take bookings, sell and grow online.',
        cta="openQuoteModal('Web Development')", cta_label='Start your project',
        checks=['Live sites', 'Websites &amp; systems', 'Built for SA businesses'],
        body=[WORK, 'class="sec process"', 'id="reviews"'],
    ),
    dict(
        file='services.html', crumb='Services', nav='services.html', mode=None,
        title='Services | Websites, Business Systems, IT Support &amp; Branding | Axe Connect',
        desc='All Axe Connect services: website design and development, business systems and dashboards, domains and branding, Google Business Profile, social media management and IT support in Pretoria.',
        service=None,
        eyebrow='Our services',
        h1='Everything your business needs, <em>in one team.</em>',
        lead='Websites and complete business systems for clients anywhere, the online presence that gets you found, and hands-on IT support in Pretoria. Pick one service or let us take care of all of it.',
        cta='openQuoteModal()', cta_label='Request a quote',
        checks=['Websites &amp; systems', 'Branding &amp; online presence', 'IT support'],
        body=['id="outsourcing"', 'class="sec process"', 'id="reviews"'],
    ),
    dict(
        file='about.html', crumb='About', nav='about.html', mode=None,
        title='About Axe Connect | Software &amp; Web Developer and IT Support, South Africa',
        desc='Axe Connect is a South African software, web and IT team. We build brand-aligned websites and business systems for clients anywhere, and provide IT support in Pretoria.',
        service=None,
        eyebrow='About us',
        h1='Built by people, <em>not prompts.</em>',
        lead='Axe Connect is a South African software, web and IT team. We build websites and business systems that match your brand and speak to your clients, and we keep computers and offices running in Pretoria.',
        cta='openQuoteModal()', cta_label='Work with us',
        checks=['Available 24/7', 'Clear quotes', 'Kept in the loop'],
        body=['id="about"', 'class="sec process"', 'id="reviews"'],
    ),
    dict(
        file='contact.html', crumb='Contact', nav='contact.html', mode=None,
        title='Contact Axe Connect | Get a Quote · 060 795 0837 · Available 24/7',
        desc='Contact Axe Connect for websites, business systems, branding, social media or IT support. Call or WhatsApp 060 795 0837, email info@axeconnect.co.za. Available 24/7.',
        service=None,
        eyebrow='Contact',
        h1='Let\'s talk about <em>what you need.</em>',
        lead='Call, WhatsApp or email us, or send a quote request. We are available 24/7 and come back to you with clear recommendations and pricing.',
        cta='openQuoteModal()', cta_label='Request a quote',
        checks=['Available 24/7', 'Quick replies', 'Clear quotes'],
        body=[CONTACT, 'class="sec process"'],
    ),
]


# ---- Industry landing pages: real case studies, one per kind of business ----
def niche(n):
    """Build the body sections for an industry page from a dict of copy."""
    chips = ''.join(f'<li>{c}</li>' for c in n['chips'])
    feats = ''.join(f'<div class="feat"><svg class="icon" aria-hidden="true"><use href="#i-check-circle"/></svg><div><b>{t}</b><p>{d}</p></div></div>' for t, d in n['features'])
    figs = ''.join(f'<figure><img src="portfolio/{img}" srcset="portfolio/{img[:-5]}-640.webp 640w, portfolio/{img} 1280w" sizes="(max-width: 720px) 92vw, 640px" width="1280" height="800" loading="lazy" decoding="async" alt="{alt}"><figcaption><b>{cap}</b></figcaption></figure>' for img, alt, cap in n['shots'])
    why = f"""<section class="sec">
  <div class="wrap">
    <div class="sec-head">
      <div>
        <span class="eyebrow">{n['why_eyebrow']}</span>
        <h2>{n['why_h2']}</h2>
      </div>
      <p>{n['why_p']}</p>
    </div>
    <ul class="b-tags area-tags">{chips}</ul>
  </div>
</section>"""
    include = f"""<section class="sec">
  <div class="wrap">
    <div class="sec-head">
      <div>
        <span class="eyebrow">What you get</span>
        <h2>{n['inc_h2']}</h2>
      </div>
      <p>{n['inc_p']}</p>
    </div>
    <div class="feat-grid">{feats}</div>
  </div>
</section>"""
    example = f"""<section class="sec">
  <div class="wrap">
    <div class="sec-head">
      <div>
        <span class="eyebrow">Real example</span>
        <h2>{n['ex_h2']}</h2>
      </div>
      <p>{n['ex_p']} <a href="{n['ex_url']}" target="_blank" rel="noopener">Visit {n['ex_name']} {ARROW}</a></p>
    </div>
    <div class="case-more">{figs}</div>
  </div>
</section>"""
    return [why, include, example]


NICHES = [
    dict(
        file='website-for-photographers.html', crumb='Photographer Websites',
        title='Website for Photographers &amp; Photo Studios | Axe Connect',
        desc='Websites for photographers and photo studios in South Africa: a gallery, online booking with deposits and a manager you run yourself. Be found on Google, not only Instagram.',
        service='Website design for photographers and photo studios',
        eyebrow='For photographers &amp; photo studios',
        h1='A website for your photo studio, <em>that books clients for you.</em>',
        lead='Instagram shows your work to people who already follow you. A website puts your studio in front of people searching Google for a photographer, lets them see your gallery and prices, and books and takes deposits while you are behind the camera.',
        cta="openQuoteModal('Web Development')", cta_label='Get a studio website quote',
        checks=['Online booking', 'Gallery that sells', 'Found on Google'],
        why=dict(why_eyebrow='Why not only social media', why_h2='Be found by people <em>who do not follow you yet.</em>',
                 why_p='When someone searches for a photo studio near them, Google shows websites, not Instagram feeds. If your studio has no website, those customers book a competitor instead. A website also stays yours: your gallery, your prices and your bookings are not at the mercy of an algorithm.',
                 chips=['Studio photography', 'Weddings &amp; events', 'Portraits &amp; family', 'Matric &amp; graduation', 'Videography', 'Photo printing']),
        inc_h2='Everything a photo studio needs, <em>in one site.</em>',
        inc_p='Built for how studios actually work: show your best work, let clients choose a time, and keep your own diary under control.',
        features=[('Gallery by category', 'Organise photos by session type, backdrop or event, with filters and a full-screen viewer that works on phones.'),
                  ('Online booking with deposits', 'Clients pick a session, an open date and a time, and can pay a deposit to secure it, so fewer no-shows and less WhatsApp back-and-forth.'),
                  ('A manager you run yourself', 'Upload photos, open and close dates, see bookings and post specials from a simple dashboard. No developer needed for day-to-day changes.'),
                  ('Newsletter and specials', 'Collect sign-ups and send promotions to past clients so your quiet months fill up.'),
                  ('Google visibility built in', 'Page titles, descriptions, structured data, a sitemap and Google Search Console set up, plus a Google Business Profile so "photo studio near me" can find you.'),
                  ('WhatsApp and contact buttons', 'One tap to message you, call you or find your location, because most clients will contact you from their phone.')],
        ex_h2='Built for J Masocha Photography, <em>a working studio.</em>',
        ex_p='A website and online booking system for a photography, videography and printing studio: gallery sorted by backdrop, bookings with open dates, times and deposits, and a website manager the owner runs.',
        ex_name='J Masocha Photography', ex_url='https://www.jmasochaphoto.co.za/',
        shots=[('jmasocha-home.webp', 'J Masocha Photography website homepage', 'Homepage'),
               ('jmasocha-gallery.webp', 'J Masocha Photography gallery grouped by backdrop with filters', 'Gallery with filters'),
               ('jmasocha-booking.webp', 'J Masocha Photography online booking: choose a session, date and time', 'Online booking')],
        faq=('Photographer websites', 'Photographer website questions', [
            ('Can clients book and pay a deposit on my website?', 'Yes. Clients choose a session, an open date and a time, and you can ask for a deposit to secure the booking. You see every booking in your dashboard.'),
            ('Can I add and change photos myself?', 'Yes. You get a simple manager to upload photos, organise galleries, open or close dates and post specials, without calling a developer.'),
            ('Can clients download their photos from a private gallery?', 'Yes, a private client gallery can be added. Storing many high-resolution photos costs extra because of the storage needed, and we recommend the best option for your volume in the quote.'),
            ('Will my studio show up when people search "photo studio near me"?', 'We set up everything that helps: SEO basics, structured data, Search Console and a Google Business Profile. Rankings depend on competition and take time, so no one can honestly guarantee position one, but without a website you cannot appear at all.'),
            ('How long does it take and what does it cost?', 'Most websites are delivered within 2 weeks or less. Request a quote and we will send a clear price based on what you need, with no hidden costs.'),
        ]),
    ),
    dict(
        file='website-for-plumbers-contractors.html', crumb='Plumber &amp; Contractor Websites',
        title='Website for Plumbers, Electricians &amp; Contractors | Axe Connect',
        desc='Websites for plumbers, electricians and contractors in South Africa: online quote requests, job tracking, quotes and invoices from one dashboard. Get found on Google.',
        service='Website and job management systems for plumbers and contractors',
        eyebrow='For plumbers, electricians &amp; contractors',
        h1='A website that brings in <em>jobs, quotes and invoices.</em>',
        lead='When a pipe bursts or the power trips, people search Google and call the first trusted name they find. We build your website and the job system behind it: customers request quotes online, you manage jobs and send quotes and invoices from one dashboard.',
        cta="openQuoteModal('Web Development')", cta_label='Get a contractor website quote',
        checks=['Quote requests online', 'Job tracking', 'Quotes &amp; invoices'],
        why=dict(why_eyebrow='Why a website matters for trades', why_h2='Be the name people find <em>when they need you.</em>',
                 why_p='Most customers look for a plumber or electrician online, often in an emergency. A professional website with your services, areas, registrations and a simple way to request a quote builds trust before you even pick up the phone.',
                 chips=['Plumbers', 'Electricians', 'Builders &amp; renovators', 'Painters', 'Roofing', 'Maintenance companies']),
        inc_h2='Built for the way trades <em>take on work.</em>',
        inc_p='From the first enquiry to the paid invoice, everything is in one connected system.',
        features=[('Quote requests with photo upload', 'Customers describe the problem and attach photos, so you can quote faster and arrive prepared.'),
                  ('Ticket numbers and job tracking', 'Every request gets a ticket number and a tracking page, so customers always know where their job stands.'),
                  ('Admin dashboard', 'Jobs, site-visit bookings and messages in one place, instead of scattered across WhatsApp and notebooks.'),
                  ('Quotes and invoices as PDFs', 'Create quotes and invoices, email them as PDFs and issue paid receipts straight from the dashboard.'),
                  ('Automatic reminders', 'Visit reminders and a daily summary email keep you and your customers on schedule.'),
                  ('Show your credentials', 'Display your registrations, service areas and reviews so customers trust you before they call.')],
        ex_h2='Built for Zicco Plumbers, <em>a PIRB-registered plumber.</em>',
        ex_p='A website and job management system where customers request quotes online and track their job, and the business runs requests, quotes and invoices from its own dashboard.',
        ex_name='Zicco Plumbers', ex_url='https://www.ziccoplumbers.co.za/',
        shots=[('zicco-1.webp', 'Zicco Plumbers website homepage', 'Homepage'),
               ('zicco-2.webp', 'Zicco Plumbers website service and quote request pages', 'Quote requests')],
        faq=('Contractor websites', 'Plumber and contractor website questions', [
            ('Can customers request a quote on my website?', 'Yes. Every service page can have a quote form with photo upload, and each request gets a ticket number so nothing is lost.'),
            ('Can I send quotes and invoices from the system?', 'Yes. You can create quotes and invoices in your dashboard, email them to the customer as PDFs and issue paid receipts.'),
            ('Will people find me on Google?', 'We set up SEO basics, structured data, Search Console and a Google Business Profile so you can appear when people search for your service in your area. Results take time and depend on competition.'),
            ('How long will it take and what does it cost?', 'Most websites are delivered within 2 weeks or less. Request a quote and we will send a clear price for what you need.'),
        ]),
    ),
    dict(
        file='website-for-hotels-guesthouses.html', crumb='Hotel &amp; Guesthouse Websites',
        title='Website for Hotels, Guesthouses &amp; B&amp;Bs | Axe Connect',
        desc='Websites for hotels, guesthouses, lodges and B&amp;Bs in South Africa: a rooms showcase, photo gallery and booking form so guests can book direct.',
        service='Website design for hotels, guesthouses and accommodation',
        eyebrow='For hotels, guesthouses &amp; lodges',
        h1='A website that fills your rooms <em>with direct bookings.</em>',
        lead='Booking sites take a commission on every guest. Your own website shows your rooms and photos beautifully, answers questions, and lets guests send a booking request directly to you, found on Google when travellers search for where to stay.',
        cta="openQuoteModal('Web Development')", cta_label='Get an accommodation website quote',
        checks=['Rooms showcase', 'Booking form', 'Photo gallery'],
        why=dict(why_eyebrow='Why your own website', why_h2='Take bookings <em>directly from guests.</em>',
                 why_p='Travellers search Google and look at photos before they book. Your own website gives you a professional first impression, keeps guests talking to you instead of a booking platform, and builds your brand year after year.',
                 chips=['Hotels', 'Guesthouses', 'Lodges', 'B&amp;Bs', 'Self-catering', 'Event venues']),
        inc_h2='What an accommodation website <em>needs.</em>',
        inc_p='Show the experience, make booking easy, and make it simple to get in touch.',
        features=[('Book-a-room form', 'Guests choose dates, room type and number of guests, add special requests and send them straight to you.'),
                  ('Rooms showcase', 'A page for each room type with photos, facilities and details, so guests know exactly what to expect.'),
                  ('Gallery of the property', 'Show the rooms, the grounds, the beach or the activities, in a gallery that loads fast on phones.'),
                  ('Contact and directions', 'Phone, WhatsApp, email and map details so guests can reach you easily.'),
                  ('Newsletter sign-up', 'Collect guest emails and send them offers and seasonal specials.'),
                  ('Found on Google', 'SEO basics, structured data and a Google Business Profile so travellers find your property when they search.')],
        ex_h2='Built for Doxa Beach Hotel, <em>a hotel with online booking.</em>',
        ex_p='A hotel website with an online room booking form, a rooms showcase and a gallery of the beach and activities.',
        ex_name='Doxa Beach Hotel', ex_url='https://doxabeachhotel.com/',
        shots=[('doxa-1.webp', 'Doxa Beach Hotel website homepage and booking', 'Homepage and booking'),
               ('doxa-2.webp', 'Doxa Beach Hotel rooms and gallery pages', 'Rooms and gallery')],
        faq=('Accommodation websites', 'Hotel and guesthouse website questions', [
            ('Can guests book a room on the website?', 'Yes. We build a booking form where guests pick dates, room type and number of guests and send you the request. Online deposits or payments can be added if you need them.'),
            ('Can I update rooms and photos myself?', 'Yes. We can give you a simple dashboard to update rooms, photos and details so the site stays accurate.'),
            ('Will my property show up on Google?', 'We set up SEO basics, structured data, Search Console and a Google Business Profile. Rankings depend on competition and location, and they take time.'),
            ('How long does it take and what does it cost?', 'Most websites are delivered within 2 weeks or less. Request a quote and we will send a clear price for what you need.'),
        ]),
    ),
    dict(
        file='website-for-accountants-consultants.html', crumb='Accountant &amp; Consultant Websites',
        title='Website for Accountants, Attorneys &amp; Consultants | Axe Connect',
        desc='Professional websites for accountants, attorneys and consultants in South Africa: service pages, client portal links, WhatsApp contact and insight posts that get you found.',
        service='Website design for accountants, attorneys and professional services',
        eyebrow='For accountants, attorneys &amp; consultants',
        h1='A professional website <em>that builds trust before the first call.</em>',
        lead='Clients choose professionals they trust. We build a clear, credible website with service pages, your registrations, easy contact and helpful articles, so people searching for accounting, tax, legal or advisory help can find you and feel confident.',
        cta="openQuoteModal('Web Development')", cta_label='Get a professional services quote',
        checks=['Service pages', 'Client portal link', 'WhatsApp contact'],
        why=dict(why_eyebrow='Why professional firms need one', why_h2='Look as capable online <em>as you are in person.</em>',
                 why_p='Referrals still matter, but most clients check a firm online before they get in touch. A professional website with clear services, credentials and contact options turns that check into an enquiry.',
                 chips=['Accountants', 'Tax practitioners', 'Attorneys', 'Business advisors', 'Consultants', 'Financial services']),
        inc_h2='A site that explains <em>what you do and why to trust you.</em>',
        inc_p='Clear structure, plain language and easy ways to reach you.',
        features=[('Service pages', 'A page for each service, such as accounting, tax and advisory, so people searching for that exact service can find you.'),
                  ('Client portal link', 'Send existing clients straight to your portal or document system from a clear button.'),
                  ('WhatsApp and contact buttons', 'One tap for new clients to message or call you, on any device.'),
                  ('Insights and deadline posts', 'Publish helpful articles and tax deadline reminders that build trust and bring in search traffic.'),
                  ('Credentials and team', 'Show your registrations, experience and team so visitors know who they are dealing with.'),
                  ('SEO foundations', 'Titles, descriptions, structured data, sitemap, Search Console and a Google Business Profile.')],
        ex_h2='Built for POG Advisory &amp; Chartered Accountants, <em>a SAICA-registered firm.</em>',
        ex_p='A modern, professional website for an accounting, tax and business advisory firm, with service pages, a link to the client portal, a WhatsApp contact button and financial insight posts.',
        ex_name='POG Advisory', ex_url='https://pogidja.co.za/',
        shots=[('pogidja-1.webp', 'POG Advisory and Chartered Accountants website homepage', 'Homepage'),
               ('pogidja-2.webp', 'POG Advisory service pages', 'Service pages')],
        faq=('Professional services websites', 'Accountant and consultant website questions', [
            ('Can you link my existing client portal?', 'Yes. We add a clear client portal button that sends clients to your existing portal or document system.'),
            ('Can I publish articles and tax deadline posts?', 'Yes. We can add an insights section so you can publish helpful posts that build trust and help people find you on Google.'),
            ('Will clients be able to contact me on WhatsApp?', 'Yes. We add WhatsApp, call and email buttons so people can reach you in one tap.'),
            ('How long does it take and what does it cost?', 'Most websites are delivered within 2 weeks or less. Request a quote and we will send a clear price for what you need.'),
        ]),
    ),

    dict(
        file='website-for-caterers-event-planners.html', crumb='Caterer &amp; Event Websites',
        title='Website for Caterers &amp; Event Planners | Axe Connect',
        desc='Websites for caterers, decor and event planners in South Africa: menus and packages, photo gallery, online quote and date requests, found on Google and WhatsApp.',
        service='Website design for caterers, decor and event planners',
        eyebrow='For caterers, decor &amp; event planners',
        h1='A website that turns event enquiries <em>into bookings.</em>',
        lead='Clients planning a wedding, funeral or party search Google and compare caterers and decor by photos and packages before they call. We build your website so they can see your menus, packages and photos and send a quote request in one tap, even at night.',
        cta="openQuoteModal('Web Development')", cta_label='Get an events website quote',
        checks=['Menus &amp; packages', 'Quote requests', 'Photo gallery'],
        why=dict(why_eyebrow='Why events businesses need one', why_h2='Be the caterer people <em>find and trust.</em>',
                 why_p='Most event clients scroll photos, compare prices and message several suppliers. A website with your best photos, clear packages and an easy quote form puts you ahead of suppliers who only have a social media page, and your work stays online for the next client.',
                 chips=['Catering', 'Wedding decor', 'Event planners', 'Funeral &amp; spit braai catering', 'Party hire', 'Balloons &amp; decor']),
        inc_h2='Built for how events <em>get booked.</em>',
        inc_p='Show your best work, make it easy to ask for a quote, and keep your dates under control.',
        features=[('Menus and packages', 'Show your menus, packages and what is included, so clients know what to expect before they message you.'),
                  ('Gallery of your events', 'Weddings, parties and functions you have catered or decorated, in a fast gallery that works on phones.'),
                  ('Quote and date requests', 'Clients choose the event type, date and number of guests and send a request that lands in your inbox. Booked dates can be blocked so you avoid double bookings.'),
                  ('Deposits to secure the date', 'Ask for a deposit to secure the booking, the way the booking system we built for J Masocha Photography works.'),
                  ('WhatsApp and call buttons', 'One tap for clients to message or call you, because most event enquiries start on WhatsApp.'),
                  ('Found on Google', 'SEO basics, structured data and a Google Business Profile so people searching for catering or decor in your area can find you.')],
        ex_h2='The booking system behind it, <em>built for a working studio.</em>',
        ex_p='We built an online booking system with open dates, times and deposits for J Masocha Photography. The same approach lets your clients request and secure event dates.',
        ex_name='J Masocha Photography', ex_url='https://www.jmasochaphoto.co.za/',
        shots=[('jmasocha-booking.webp', 'J Masocha Photography online booking: choose a session, date and time', 'Online booking with open dates and times'),
               ('jmasocha-home.webp', 'J Masocha Photography website homepage', 'Homepage'),
               ('jmasocha-gallery.webp', 'J Masocha Photography gallery with filters', 'Gallery with filters')],
        faq=('Events websites', 'Caterer and event planner website questions', [
            ('Can clients request a quote and a date on my website?', 'Yes. Clients send the event type, date, number of guests and any requests, and you receive it by email and in your dashboard.'),
            ('Can I show my menus and prices?', 'Yes. You can show full prices, "from" prices, or ask clients to request a quote, whichever suits your business.'),
            ('I only have a Facebook or Instagram page. Why do I need a website?', 'A social page mainly reaches the people who already follow you. A website can be found by people searching Google, shows your packages and photos in one place, and stays yours whatever the platforms change.'),
            ('Will people find me on Google?', 'We set up SEO basics, structured data, Search Console and a Google Business Profile. Rankings depend on competition and take time, so no one can honestly guarantee position one.'),
            ('How long does it take and what does it cost?', 'Most websites are delivered within 2 weeks or less. Request a quote and we will send a clear price for what you need.'),
        ]),
    ),
    dict(
        file='website-for-salons-barbers.html', crumb='Salon &amp; Barber Websites',
        title='Website for Salons, Barbers &amp; Beauty Businesses | Axe Connect',
        desc='Websites for hair salons, barbers, nail and beauty businesses in South Africa: price list, gallery, online booking and WhatsApp, found on Google near you.',
        service='Website design for salons, barbers and beauty businesses',
        eyebrow='For salons, barbers &amp; beauty',
        h1='A website that fills your chair <em>and your diary.</em>',
        lead='People search Google for a salon or barber near them and choose by photos, prices and how easy it is to book. We build your website with your price list, your best work and online booking, so clients can book without waiting for a WhatsApp reply.',
        cta="openQuoteModal('Web Development')", cta_label='Get a salon website quote',
        checks=['Online booking', 'Price list &amp; gallery', 'Found on Google'],
        why=dict(why_eyebrow='Why beauty businesses need one', why_h2='Get booked by people <em>searching near you.</em>',
                 why_p='Most new clients find a salon or barber by searching Google and looking at photos. A website with your prices, your work and a simple way to book turns searchers into regulars, and saves you hours of messaging.',
                 chips=['Hair salons', 'Barbers', 'Nail technicians', 'Braiding &amp; weaves', 'Makeup artists', 'Spas &amp; beauty']),
        inc_h2='Everything your clients <em>check before they book.</em>',
        inc_p='Prices, photos, times and a booking button, in one place that works on a phone.',
        features=[('Services and price list', 'List every service with its price and duration so clients know what to expect before they arrive.'),
                  ('Gallery of your work', 'Show your best styles in a fast gallery. Your work is what sells you.'),
                  ('Online booking with open times', 'Clients choose a service, date and time you have open, the way the booking system we built for J Masocha Photography works, with no back-and-forth messages.'),
                  ('Deposits to cut no-shows', 'Ask for a small deposit to secure longer appointments, so empty slots cost you less.'),
                  ('WhatsApp, call and directions', 'One tap to message, call or get directions to your shop.'),
                  ('Found on Google', 'SEO basics and a Google Business Profile so people searching for a salon or barber near them can find you.')],
        ex_h2='The booking system behind it, <em>built for a working studio.</em>',
        ex_p='We built an online booking system with open dates, times and deposits for J Masocha Photography. The same approach lets your clients book appointments at your salon or barbershop.',
        ex_name='J Masocha Photography', ex_url='https://www.jmasochaphoto.co.za/',
        shots=[('jmasocha-booking.webp', 'J Masocha Photography online booking: choose a session, date and time', 'Online booking with open dates and times'),
               ('jmasocha-home.webp', 'J Masocha Photography website homepage', 'Homepage'),
               ('jmasocha-gallery.webp', 'J Masocha Photography gallery with filters', 'Gallery with filters')],
        faq=('Salon websites', 'Salon and barber website questions', [
            ('Can clients book appointments online?', 'Yes. Clients pick a service, a date and a time you have open, and you see every booking in your dashboard.'),
            ('Can I still take walk-ins?', 'Yes. You decide which times are open for online booking, so walk-ins and bookings can work together.'),
            ('Can I change my prices and photos myself?', 'Yes. You can get a simple dashboard to update prices, services and photos without calling a developer.'),
            ('Will people find me on Google?', 'We set up SEO basics, structured data, Search Console and a Google Business Profile. Rankings depend on competition and location, and they take time.'),
            ('How long does it take and what does it cost?', 'Most websites are delivered within 2 weeks or less. Request a quote and we will send a clear price for what you need.'),
        ]),
    ),
]


def faqs_in(markup):
    out = []
    for q, a in re.findall(r'<details class="faq-item"[^>]*>\s*<summary><h3>(.*?)</h3>.*?</summary>\s*<p>(.*?)</p>', markup, re.S):
        clean = lambda t: html.unescape(re.sub(r'<[^>]+>', '', t)).strip()
        out.append({'@type': 'Question', 'name': clean(q), 'acceptedAnswer': {'@type': 'Answer', 'text': clean(a)}})
    return out


def jsonld(p, url, main):
    plain = lambda t: html.unescape(re.sub(r'<[^>]+>', '', t))
    graph = [{
        '@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': plain(p['title']),
        'description': plain(p['desc']), 'isPartOf': {'@type': 'WebSite', 'url': SITE, 'name': 'Axe Connect'},
        'about': {'@id': SITE + '#business'},
    }, {
        '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': SITE},
            {'@type': 'ListItem', 'position': 2, 'name': plain(p['crumb']), 'item': url}],
    }]
    if p.get('service'):
        graph.append({
            '@type': 'Service', 'name': p['service'], 'serviceType': p['service'], 'url': url,
            'description': plain(p['desc']),
            'provider': {'@type': 'ProfessionalService', '@id': SITE + '#business', 'name': 'Axe Connect',
                         'url': SITE, 'telephone': '+27607950837', 'email': 'info@axeconnect.co.za'},
            'areaServed': ([{'@type': 'City', 'name': a} for a in p['areas']] + [{'@type': 'Country', 'name': 'South Africa'}] if p.get('areas')
                           else {'@type': 'City', 'name': 'Pretoria'} if p.get('area') else {'@type': 'Country', 'name': 'South Africa'}),
        })
    faqs = faqs_in(main)
    if faqs:
        graph.append({'@type': 'FAQPage', 'mainEntity': faqs})
    return ('<script type="application/ld+json">\n'
            + json.dumps({'@context': 'https://schema.org', '@graph': graph}, indent=2, ensure_ascii=False)
            + '\n</script>')


def build(p):
    url = SITE + p['file']
    head_end = SRC.index('<body>')
    head = SRC[:head_end]
    attrs = f'lang="en" data-mode="{p["mode"] or "web"}" data-page="{p["file"][:-5]}"'
    if p['mode']:
        attrs += f' data-page-mode="{p["mode"]}"'
    head = head.replace('<html lang="en" data-mode="web">', f'<html {attrs}>', 1)
    head = re.sub(r'<title>.*?</title>', f'<title>{p["title"]}</title>', head, 1, re.S)
    head = re.sub(r'<meta name="description" content=".*?"/>', f'<meta name="description" content="{p["desc"]}"/>', head, 1)
    head = re.sub(r'<meta name="keywords" content=".*?"/>\n', '', head, 1)
    head = re.sub(r'<!-- Replace with your real live URL once hosted -->\n', '', head)
    head = re.sub(r'<!-- Replace og-image.jpg.*?-->\n', '', head)
    head = head.replace('<link rel="canonical" href="https://axeconnect.co.za/"/>', f'<link rel="canonical" href="{url}"/>')
    head = head.replace('<meta property="og:url" content="https://axeconnect.co.za/"/>', f'<meta property="og:url" content="{url}"/>')
    for k in ('og:title', 'twitter:title'):
        head = re.sub(rf'(<meta (?:property|name)="{k}" content=").*?("/>)', rf'\g<1>{p["title"]}\g<2>', head, 1)
    for k in ('og:description', 'twitter:description'):
        head = re.sub(rf'(<meta (?:property|name)="{k}" content=").*?("/>)', rf'\g<1>{p["desc"]}\g<2>', head, 1)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>\n', '', head, flags=re.S)

    top = SRC[head_end:SRC.index('<main id="home">')]
    top = top.replace('<a href="./" class="active" data-sec="top">Home</a>', '<a href="./" data-sec="top">Home</a>', 1)
    if p['nav']:
        top = top.replace(f'<a href="{p["nav"]}"', f'<a href="{p["nav"]}" class="active" aria-current="page"', 1)

    parts = [phero(p)]
    for b in p['body']:
        parts.append(b if b.startswith('<section') else section(b))
    if p.get('faq'):
        parts.append(faq_block(p['faq'][2], p['faq'][0], p['faq'][1]))
    parts.append(see_also(p['file']))
    main = '\n\n'.join(parts)

    tail = SRC[SRC.index('<section id="contact" class="cta">'):]
    if p['file'] == 'social-media-management.html':
        tail = tail.replace('onclick="openQuoteModal()"><svg class="icon" aria-hidden="true"><use href="#i-clipboard"/></svg> Request a quote',
                            'onclick="openSocialEnquiry(event)"><svg class="icon" aria-hidden="true"><use href="#i-clipboard"/></svg> Ask about social media', 1)

    head = head.replace('</style>\n', '</style>\n' + jsonld(p, url, main) + '\n', 1)
    out = (f'<!-- Generated from index.html by tools/build_pages.py. Edit the generator or index.html, then re-run it. -->\n'
           + head + top + '<main id="main">\n' + main + '\n\n' + tail)
    out = out.replace('<!DOCTYPE html>', '', 1)
    (ROOT / p['file']).write_text('<!DOCTYPE html>\n' + out, encoding='utf-8')


def sitemap():
    rows = [(SITE, 'monthly', '1.0')] + [(SITE + p['file'], 'monthly', '0.9' if p['service'] else '0.7') for p in PAGES] \
        + [(SITE + 'terms.html', 'yearly', '0.3'), (SITE + 'privacy.html', 'yearly', '0.3')]
    blog = ROOT / 'blog'  # built by tools/build_blog.py
    if (blog / 'index.html').exists():
        rows.append((SITE + 'blog/', 'weekly', '0.6'))
        rows += [(SITE + 'blog/' + f.name, 'monthly', '0.6') for f in sorted(blog.glob('*.html')) if f.name != 'index.html']
    body = ''.join(f'  <url>\n    <loc>{u}</loc>\n    <changefreq>{c}</changefreq>\n    <priority>{pr}</priority>\n  </url>\n' for u, c, pr in rows)
    (ROOT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + '</urlset>\n', encoding='utf-8')


for n in NICHES:
    PAGES.append(dict(
        file=n['file'], crumb=n['crumb'], nav='services.html', mode='web',
        title=n['title'], desc=n['desc'], service=n['service'], eyebrow=n['eyebrow'], h1=n['h1'], lead=n['lead'],
        cta=n['cta'], cta_label=n['cta_label'], checks=n['checks'],
        body=niche(n['why'] | {k: n[k] for k in ('inc_h2','inc_p','ex_h2','ex_p','ex_name','ex_url','shots','features')}),
        faq=n['faq'],
    ))

for page in PAGES:
    build(page)
sitemap()
print('built', ', '.join(p['file'] for p in PAGES))
