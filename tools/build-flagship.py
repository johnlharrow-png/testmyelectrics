# Builds the landing page test pages (7 Dec 2026, Wayne: "can you make a landing page experience that's above average,
# I've given you free run"): eicr-certificate.html, about.html and contact.html.
#
# /eicr-certificate is built from scratch against what Google says it rates for landing page experience
# (support.google.com/google-ads/answer/6238826 and 1722122, the 5 Feb 2025 navigation model), not from the ad-page
# template in build-landing-pages.py:
#   - the page delivers what the [eicr certificate] ad promises, in the first screen, and shows the certificate itself;
#   - useful, original content about the certificate (what's in it, what the result means, when you need one);
#   - a menu of real pages (prices, what's checked, landlords, areas, about, contact), not jumps down the same page;
#   - every claim checkable (registers, Companies House, insurance, complaints).
# About and Contact exist so the menu leads to real pages. Facts match terms.html, letting-agents.html and the
# booking app; keep them in step. Log every change in eicr-field-pro/docs/google-ads/testmyelectrics/lpe-test-log.md.
#     python tools/build-flagship.py      (after build-landing-pages.py and build-guides.py)
import re
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_common import (EMAIL, EICR_FROM, ROOT, SRC, build_page, cfg, check, faq_section, icon, inline_css,  # noqa: E402
                         pspan, rules)

CIRCUITS = cfg('EICR_DOM.included')
EXTRA = f'{pspan("EICR_DOM.extra")} + VAT'
PHONE = '<a href="tel:+443302297314" data-phone-link><span data-phone>0330 229 7314</span></a>'
NAPIT_REG = 'https://search.napit.org.uk/'
TRUSTMARK = ('https://www.trustmark.org.uk/firms/UK%20Sustainability%20Group%20Limited-2585335-CM3%208AB'
             '?id=f4fbdf56-447c-4bb0-abc3-0ff2ad235b8d')
COMPANIES_HOUSE = 'https://find-and-update.company-information.service.gov.uk/company/13349877'

# Pieces of /book-online reused as they are: the trust strip, the Google rating badge and Wayne's photo strip
TRUST_STRIP = re.search(r'    <!-- 2\. Trust strip.*?</section>\n', SRC, re.S).group(0)
RATING = re.search(r'          <!-- Google rating:.*?</a>\n', SRC, re.S).group(0)
WHO = re.search(r'          <div class="bo-who">.*?</div>\n', SRC, re.S).group(0)

# The menu: real pages only (Google's Feb 2025 navigation model looks for "helpful navigation options")
NAV = [('/eicr-prices', 'Prices'), ('/eicr-test', "What's checked"), ('/landlord-eicr', 'Landlords'),
       ('/eicr-near-me', 'Areas'), ('/about', 'About us'), ('/contact', 'Contact')]


def real_menu(page, cta):
    """Header and phone menus link to real pages; every button says what this page's ads say."""
    desk = '\n'.join(f'        <a href="{h}">{t}</a>' for h, t in NAV)
    page = re.sub(r'(<nav class="nav" aria-label="Main">\n).*?(\n      </nav>)', lambda m: m.group(1) + desk + m.group(2),
                  page, count=1, flags=re.S)
    mob = '\n'.join(f'      <a href="{h}">{t}</a>' for h, t in NAV)
    page = re.sub(r'(<nav class="mobile-nav"[^>]*>\n).*?(\n      <a href="tel:)', lambda m: m.group(1) + mob + m.group(2),
                  page, count=1, flags=re.S)
    return page.replace('Book your EICR online', cta)


def crumbs(name):
    return (f'<nav class="fp-crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">›</span>'
            f'<span aria-current="page">{name}</span></nav>')


def booking_box(button):
    return f'''          <form class="quick-book bo-book" data-quick-book data-require-postcode aria-label="Check dates and prices for an EICR">
            <input type="hidden" name="service" value="EICR_DOM">
            <label class="qb-field">
              <span>Postcode</span>
              <input name="postcode" type="text" placeholder="e.g. CM1 1AB" autocomplete="postal-code" aria-label="Postcode" aria-required="true">
            </label>
            <button class="btn btn-volt" type="submit">{button} {icon('arrow')}</button>
            <p class="qb-hint" data-qb-hint role="status" hidden>Pop in your postcode to see dates and prices.</p>
          </form>
'''


def ticks(items, cls='bo-ticks'):
    return f'<ul class="{cls}">' + ''.join(f'<li>{icon("check")}<span>{i}</span></li>' for i in items) + '</ul>'


def section(sec_id, h2, body, intro='', cls='', anchor=''):
    intro = f'\n        <p class="fp-intro">{intro}</p>' if intro else ''
    anchor = f' id="{anchor}"' if anchor else ''
    return f'''    <section class="bo-section fp-section {cls}"{anchor} aria-labelledby="{sec_id}">
      <div class="container">
        <h2 id="{sec_id}">{h2}</h2>{intro}
        {body}
      </div>
    </section>
'''


def write(slug, title, description, main, faq, cta):
    build_page(slug, title, description, main, faq, 'Built by tools/build-flagship.py (landing page test, 7 Dec 2026).')
    path = os.path.join(ROOT, slug + '.html')
    page = open(path, encoding='utf-8').read()
    page = real_menu(page, cta)
    open(path, 'w', encoding='utf-8', newline='\n').write(page)
    return slug


pages = []

# ------------------------------------------------------------------------------------------------------------------
# /eicr-certificate: the [eicr certificate] landing page. Its ads say: "EICR Certificate From £79", "Book Your EICR
# Certificate", "EICR Certificate Online", "NAPIT-registered electricians", "Book a slot online", "Your EICR
# certificate is emailed and saved in your online account", "Free rescheduling", "Free Smoke & CO Alarm Check".
# ------------------------------------------------------------------------------------------------------------------
CERT_CTA = 'Book your EICR certificate'
SIZES = [('studio', 'Studio flat'), ('bed1', '1 bedroom'), ('bed2', '2 bedrooms'), ('bed3', '3 bedrooms'),
         ('bed4', '4 bedrooms'), ('bed5', '5 bedrooms'), ('bed6', '6 bedrooms')]
PRICE_ROWS = ''.join(f'<tr><th scope="row">{label}</th><td>{pspan("EICR_DOM." + key)} + VAT</td></tr>' for key, label in SIZES)

CERT_FAQ = [
    ('How long is an EICR certificate valid?',
     'The certificate gives the date your next inspection is due. For a rented home that is at most 5 years, or '
     'sooner if the report says so. For a home you live in, every 10 years is recommended, and whenever you move in.'),
    ('Is an EICR certificate the same as an electrical safety certificate?',
     'Yes. Landlords and letting agents often call it an electrical safety certificate or a landlord electrical '
     'certificate. Its proper name is an Electrical Installation Condition Report (EICR). An older name is a PIR.'),
    ('How quickly do I get the certificate?',
     'It is emailed to you by the next working day after the visit, once your booking is paid in full, and saved in '
     'your online account. Enter your postcode at the top of this page to see the next free dates.'),
    ('Do I still get a certificate if the result is Unsatisfactory?',
     'Yes. You get the full report either way. It lists each item that needs attention with its code, and we send a '
     'quote for the work with photos. Nothing is done without your approval.'),
    ('What if I lose my certificate?',
     'It stays in your online account, so you can download it again at any time. We email you a login link, so there '
     'is no password to remember.'),
    ('Who signs the certificate?',
     'The NAPIT-registered electrician who carried out your inspection, using the IET model form for the current '
     'wiring regulations. Our Qualified Supervisor decides the outcome of every EICR.'),
    ('Who do I need to give a copy to?',
     'If you let a property: your tenants within 28 days, new tenants before they move in, and the council within 7 '
     'days if it asks in writing. The certificate is a PDF, ready to forward.'),
]

CODES = ('<div class="bo-table-wrap"><table class="bo-table fp-codes"><caption>Every observation on the certificate has a code</caption>'
         '<thead><tr><th scope="col">Code</th><th scope="col">What it means</th><th scope="col">Effect on the result</th></tr></thead><tbody>'
         '<tr><th scope="row"><span class="code c1">C1</span></th><td>Danger present: a risk of injury now</td><td>Unsatisfactory. With your agreement we make it safe before we leave.</td></tr>'
         '<tr><th scope="row"><span class="code c2">C2</span></th><td>Potentially dangerous</td><td>Unsatisfactory. Needs putting right urgently; landlords have 28 days.</td></tr>'
         '<tr><th scope="row"><span class="code c3">C3</span></th><td>Improvement recommended</td><td>Doesn\'t fail the certificate.</td></tr>'
         '<tr><th scope="row"><span class="code fi">FI</span></th><td>Further investigation advised</td><td>Something that couldn\'t be fully checked on the day, with what\'s advised.</td></tr>'
         '</tbody></table></div>'
         '<p class="fp-note">Only a C1 or C2 makes the certificate <strong>Unsatisfactory</strong>. <a href="/eicr-explained#codes">The codes explained, with examples</a>.</p>')

CERT_MAIN = f'''  <main id="main">
    <section class="hero bo-hero fp-hero" id="book">
      <div class="hero-bg" aria-hidden="true"></div>
      <div class="hero-glow" aria-hidden="true"></div>
      <div class="container hero-inner">
        <div class="hero-copy">
          {crumbs('EICR certificates')}
          <h1>EICR certificates from <span class="hl">{EICR_FROM.replace(' + ', '&nbsp;+&nbsp;')}</span></h1>
          <p class="bo-line">Your EICR certificate from our own NAPIT-registered electricians, emailed by the next working day and saved in your online account. Book a slot online.</p>
{WHO}
{booking_box(CERT_CTA)}          {ticks([
              'Certificate emailed by the next working day',
              'Free rescheduling up to 24 hours before',
              'Free smoke, heat &amp; CO alarm check with every EICR',
              'Our own electricians, never subcontracted',
          ], 'fp-promises')}
          <p class="lp-hero-contact">Questions? Call {PHONE} or email {EMAIL}</p>
{RATING}        </div>
        <div class="hero-visual fp-cert">
          <figure>
            <img src="/assets/img/sample/eicr-summary-600.webp" srcset="/assets/img/sample/eicr-summary-600.webp 600w, /assets/img/sample/eicr-summary-1000.webp 1000w" sizes="(max-width: 760px) 300px, 470px" alt="Page 1 of a sample EICR certificate: the property, what was inspected and the overall result" width="1000" height="844" fetchpriority="high">
            <figcaption>Page 1 of the certificate you get (sample details)</figcaption>
          </figure>
        </div>
      </div>
    </section>

{TRUST_STRIP}
{section('fp-anatomy-h', 'What\'s in your EICR certificate', f"""<div class="fp-anatomy">
          <figure class="bo-sample"><img src="/assets/img/sample/eicr-summary-1000.webp" srcset="/assets/img/sample/eicr-summary-600.webp 600w, /assets/img/sample/eicr-summary-1000.webp 1000w" sizes="(max-width: 760px) 100vw, 560px" alt="Page 1 of a sample EICR: the person ordering it, the property, what was inspected and the overall result, Unsatisfactory" width="1000" height="844" loading="lazy" decoding="async"><figcaption>Page 1: who it's for, the property, what was and wasn't inspected, and the overall result.</figcaption></figure>
          <figure class="bo-sample"><img src="/assets/img/sample/eicr-observations-1000.webp" srcset="/assets/img/sample/eicr-observations-600.webp 600w, /assets/img/sample/eicr-observations-1000.webp 1000w" sizes="(max-width: 760px) 100vw, 560px" alt="The observations section of a sample EICR: one C2 item (no bonding to the gas pipe) and one C3 item (lighting circuit without RCD protection)" width="1000" height="426" loading="lazy" decoding="async"><figcaption>The observations: each one coded, with where it is and what to do about it.</figcaption></figure>
        </div>
        <ol class="bo-steps fp-parts">
          <li><strong>Summary and result.</strong> Who ordered it, the property, the reason for the inspection, the overall result (Satisfactory or Unsatisfactory) and the date the next one is due.</li>
          <li><strong>Extent and limitations.</strong> What was inspected and anything that couldn't be, such as cables buried in walls, so you know exactly what was covered.</li>
          <li><strong>Supply and earthing.</strong> The type of supply, the earthing and bonding conductors, and the main switch.</li>
          <li><strong>Observations.</strong> Anything that needs attention, each with a code and where it is.</li>
          <li><strong>Schedule of inspections.</strong> Every item on the IET checklist marked as acceptable, coded, or not applicable.</li>
          <li><strong>Test results, circuit by circuit.</strong> Continuity, insulation resistance, polarity, earth fault loop impedance and RCD trip times. A "certificate" without these isn't a full EICR.</li>
        </ol>
        <p class="bo-sample-link"><a href="/assets/sample-eicr.pdf" target="_blank" rel="noopener">See the full 8-page sample certificate (PDF)</a></p>""",
        'Every certificate we issue uses the IET model form for the current wiring regulations, BS 7671:2018+A4:2026. Here is what each part tells you.',
        anchor='bo-sample')}
{section('fp-codes-h', 'What the result means', CODES, cls='fp-alt')}
{section('fp-price-h', 'What an EICR certificate costs', f"""<div class="fp-price">
          <div class="bo-table-wrap"><table class="bo-table"><caption>Fixed prices by size of home</caption><thead><tr><th scope="col">Home</th><th scope="col">EICR certificate</th></tr></thead><tbody>{PRICE_ROWS}</tbody></table></div>
          <div>
            <h3>Included</h3>
            {ticks([f'A full inspection and test of one fuse board with up to {CIRCUITS} circuits', 'Your certificate, emailed and saved in your online account', 'A free smoke, heat &amp; CO alarm check (up to 6 alarms)', 'Free rescheduling up to 24 hours before', 'A reminder before your next one is due'])}
            <h3>Not included</h3>
            {ticks([f'Circuits over {CIRCUITS}: {EXTRA} each, counted on the day', 'Repairs: quoted separately with photos, only done with your approval', 'Parking or congestion charges, only if we have to pay them'], 'bo-ticks fp-not')}
            <p><a class="btn btn-volt" href="/#book" data-book="EICR_DOM">{CERT_CTA}</a></p>
          </div>
        </div>""", 'You see the full price, including VAT, before you pay. <a href="/eicr-prices">More on prices</a>.', anchor='pricing')}
{section('fp-when-h', 'When you need an EICR certificate', """<dl class="bo-defs">
          <div><dt>You rent out a home</dt><dd>The law in England says at least every 5 years, with a copy for your tenants within 28 days. <a href="/landlord-eicr">Landlord EICRs</a>.</dd></div>
          <div><dt>You need an HMO licence</dt><dd>Most councils ask for a current EICR with the application.</dd></div>
          <div><dt>You're selling</dt><dd>Not a legal requirement, but buyers and their solicitors often ask. A recent certificate answers them early.</dd></div>
          <div><dt>You're buying</dt><dd>Our <a href="/homebuyer-electrical-report">homebuyer's report</a> is a full EICR with a price for each repair, so you can negotiate before you exchange.</dd></div>
          <div><dt>It's your own home</dt><dd>Every 10 years is recommended, and whenever you move in.</dd></div>
          <div><dt>Someone asks for one</dt><dd>Letting agents, mortgage lenders and insurers often ask for a current certificate.</dd></div>
          <div><dt>Something's not right</dt><dd>Tripping breakers, flickering lights, scorch marks or warm sockets. Don't wait for the 10 years.</dd></div>
        </dl>""", cls='fp-alt')}
{section('fp-how-h', 'From booking to certificate', f"""<ol class="bo-steps">
          <li><strong>Book online.</strong> Enter your postcode, pick a morning or afternoon slot, Monday to Friday, and pay securely. Landlords can add their tenant's or letting agent's details so we arrange access with them.</li>
          <li><strong>The inspection.</strong> We email you when your electrician is on the way. The power goes off for short spells while circuits are tested. If we find a danger, we make it safe before we leave, with your agreement.</li>
          <li><strong>Your certificate.</strong> Emailed by the next working day, once your booking is paid in full, and saved in your online account with the date the next one is due.</li>
          <li><strong>If anything needs putting right.</strong> We send a quote with photos. Repairs done by us include testing the work and your completion certificate, with no separate re-inspection fee.</li>
        </ol>
        <p><a class="btn btn-volt" href="/#book" data-book="EICR_DOM">{CERT_CTA}</a></p>""")}
{faq_section(CERT_FAQ, 'EICR certificate questions')}
{section('fp-areas-h', 'Where we issue EICR certificates', """<p>Across Essex and East London: postcodes <span data-coverage-areas>CM, SS, CO, RM, IG, E4, EN9, CB10 and CB11</span>.</p>
        <ul class="fp-towns">
          <li><a href="/eicr-chelmsford">Chelmsford</a></li><li><a href="/eicr-colchester">Colchester</a></li><li><a href="/eicr-southend">Southend</a></li>
          <li><a href="/eicr-leigh-on-sea">Leigh-on-Sea</a></li><li><a href="/eicr-basildon">Basildon</a></li><li><a href="/eicr-benfleet">Benfleet</a></li>
          <li><a href="/eicr-billericay">Billericay</a></li><li><a href="/eicr-brentwood">Brentwood</a></li><li><a href="/eicr-harlow">Harlow</a></li>
          <li><a href="/eicr-romford">Romford</a></li><li><a href="/eicr-east-london">East London</a></li>
        </ul>
        <p>Not sure? The booking box checks your postcode before you pay anything.</p>""", cls='fp-alt')}
  </main>
'''

pages.append(write(
    'eicr-certificate',
    'EICR certificate from £79 + VAT | Book online | Essex & East London | testmyelectrics.com',
    'Book your EICR certificate online from £79 + VAT. Our own NAPIT-registered electricians across Essex and East '
    'London. Emailed by the next working day and saved in your online account.',
    CERT_MAIN, CERT_FAQ, CERT_CTA))


# ------------------------------------------------------------------------------------------------------------------
# /about and /contact: so the menu leads to real pages, and who we are is easy to check. Brand-level: no names or
# photos here (Wayne's photo goes only on pages Google ad clicks land on).
# ------------------------------------------------------------------------------------------------------------------
def plain_hero(name, h1, lead, button='Book your EICR online'):
    return f'''    <section class="eg-hero" aria-labelledby="eg-title">
      <div class="container">
        <div class="fp-plain">
          {crumbs(name)}
          <h1 id="eg-title">{h1}</h1>
          <p class="eg-lead">{lead}</p>
          <div class="eg-actions"><a class="btn btn-volt" href="/#book" data-book="EICR_DOM"><span>{button}</span></a></div>
        </div>
      </div>
    </section>
'''


ABOUT_FAQ = [
    ('Who carries out the inspections?',
     'Our own NAPIT-registered electricians. We never subcontract the work, and our Qualified Supervisor decides the '
     'outcome of every EICR.'),
    ('Who is the company behind testmyelectrics.com?',
     'testmyelectrics.com is a trading style of UK Sustainability Group Limited, registered in England and Wales, '
     'company number 13349877, with its registered office in East Hanningfield, Essex.'),
    ('Are you insured?',
     'Yes. We hold £5 million public liability insurance.'),
]

ABOUT_MAIN = f'''  <main id="main">
{plain_hero('About us', 'About testmyelectrics.com', 'Electrical safety testing for homes, landlords, schools and businesses across Essex and East London, by our own NAPIT-registered electricians. Booked online, with fixed prices and your certificate in your online account.')}
{TRUST_STRIP}
{section('fp-who-h', 'Who we are', f"""<dl class="bo-defs">
          <div><dt>The company</dt><dd>testmyelectrics.com is a trading style of UK Sustainability Group Limited, registered in England and Wales, company no. <a href="{COMPANIES_HOUSE}" target="_blank" rel="noopener">13349877</a> (Companies House record). VAT no. 383 7414 76.</dd></div>
          <div><dt>Registered office</dt><dd>Unit 21, Industrial Estate, Old Church Road, East Hanningfield, Essex CM3 8AB.</dd></div>
          <div><dt>Our electricians</dt><dd>Our own NAPIT-registered electricians, never subcontracted. Our Qualified Supervisor decides the outcome of every EICR.</dd></div>
          <div><dt>Registrations</dt><dd><a href="{NAPIT_REG}" target="_blank" rel="noopener">NAPIT</a> registered (no. 64559), <a href="{TRUSTMARK}" target="_blank" rel="noopener">TrustMark</a> licence 2585335 and Constructionline Gold.</dd></div>
          <div><dt>Insurance</dt><dd>£5 million public liability insurance.</dd></div>
        </dl>""")}
{section('fp-what-h', 'What we do', '<ul class="eg-checks">' + ''.join([
    check('file', 'EICRs for homes and landlords', f'Fixed prices from {EICR_FROM}, booked online. <a href="/eicr-certificate">EICR certificates</a>.'),
    check('key', "Homebuyer's electrical reports", 'A full EICR plus a price for each repair. <a href="/homebuyer-electrical-report">For buyers</a>.'),
    check('alarm', 'Smoke, heat and CO alarm checks', 'Free with every EICR. <a href="/smoke-co-alarm-rules">The alarm rules</a>.'),
    check('plug', 'PAT testing', 'Added to the same visit as your EICR.'),
    check('home', 'Letting agents', 'One account for every property you manage. <a href="/letting-agents">For agents</a>.'),
    check('building', 'Schools and businesses', 'Fixed wire testing, PAT and emergency lighting. <a href="/#callback">Request a quote</a>.'),
]) + '</ul>', cls='fp-alt')}
{section('fp-how2-h', 'How we work', ticks([
    'Fixed prices by size of home, with the full price shown before you pay.',
    'Your report emailed by the next working day and saved in your online account. We email a login link, so there is no password to remember.',
    'Anything that needs putting right is quoted with photos. Nothing is done without your approval.',
    'Repairs done by us include testing the work and your completion certificate, with no separate re-inspection fee.',
    'We email you before your next EICR is due.',
    'Something not right? <a href="/complaints">How we handle complaints</a>.',
]))}
{faq_section(ABOUT_FAQ, 'About us: questions')}
  </main>
'''

pages.append(write(
    'about',
    'About us | testmyelectrics.com | NAPIT-registered electricians in Essex & East London',
    'testmyelectrics.com: electrical safety testing by our own NAPIT-registered electricians across Essex and East '
    'London. A trading style of UK Sustainability Group Limited, company no. 13349877.',
    ABOUT_MAIN, ABOUT_FAQ, 'Book your EICR online'))

CONTACT_FAQ = [
    ('How do I book?',
     'Online: enter your postcode, pick a morning or afternoon slot and pay securely. You see the full price before '
     'you pay.'),
    ('Can I change my appointment?',
     'Yes, free of charge, up to 24 hours before your appointment, through your online account or by email.'),
    ('I have several properties or more than one fuse board. How do I get a price?',
     'Request a callback or email us with the details, and we will come back to you with a price for everything.'),
]

CONTACT_MAIN = f'''  <main id="main">
{plain_hero('Contact', 'Contact us', 'Book online in about a minute, or get in touch by phone or email.')}
{section('fp-ways-h', 'How to reach us', '<ul class="eg-checks">' + ''.join([
    check('calendar', 'Book online', 'Pick a slot and pay securely. <a href="/#book" data-book="EICR_DOM">Book your EICR online</a>.'),
    check('phone', 'Call us', PHONE),
    check('mail', 'Email us', EMAIL),
    check('bolt', 'Request a callback', 'Several properties, more than one fuse board, or a business? <a href="/#callback">Tell us what you need</a> and we\'ll call you back with a price.'),
    check('file', 'Already booked?', 'Your certificates, quotes, invoices and payments are in <a href="/#book" data-portal>your online account</a>.'),
    check('shield', 'Something not right?', '<a href="/complaints">How we handle complaints</a>.'),
]) + '</ul>')}
{section('fp-co-h', 'Company details', f"""<dl class="bo-defs">
          <div><dt>Trading name</dt><dd>testmyelectrics.com, a trading style of UK Sustainability Group Limited</dd></div>
          <div><dt>Company</dt><dd>Registered in England and Wales, company no. <a href="{COMPANIES_HOUSE}" target="_blank" rel="noopener">13349877</a>. VAT no. 383 7414 76.</dd></div>
          <div><dt>Registered office</dt><dd>Unit 21, Industrial Estate, Old Church Road, East Hanningfield, Essex CM3 8AB.</dd></div>
          <div><dt>Areas we cover</dt><dd><a href="/eicr-near-me">Essex and East London</a>: postcodes <span data-coverage-areas>CM, SS, CO, RM, IG, E4, EN9, CB10 and CB11</span>.</dd></div>
        </dl>""", cls='fp-alt')}
{faq_section(CONTACT_FAQ, 'Contact questions')}
  </main>
'''

pages.append(write(
    'contact',
    'Contact us | testmyelectrics.com | 0330 229 7314',
    'Contact testmyelectrics.com: book an EICR online, call 0330 229 7314 or email bookings@testmyelectrics.com. '
    'Essex and East London.',
    CONTACT_MAIN, CONTACT_FAQ, 'Book your EICR online'))

print('wrote', len(pages), 'pages:', ', '.join(pages))
inline_css()
