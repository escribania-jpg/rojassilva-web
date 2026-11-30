#!/usr/bin/env python3
"""Genera el sitio estático de Rojas Silva en docs/ (lo publica GitHub Pages).

Uso:  python3 build.py            -> genera docs/
      python3 build.py --serve    -> genera y sirve en http://localhost:8765
Todo el texto editable está en contenido.json.
"""
import json, shutil, sys, html, datetime, pathlib, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent
OUT = ROOT / "docs"
C = json.loads((ROOT / "contenido.json").read_text(encoding="utf-8"))
S, E, SERV = C["sitio"], C["escribana"], C["servicios"]
VER = datetime.datetime.now().strftime("%Y%m%d%H%M")
e = lambda s: html.escape(str(s), quote=True)

ICONS = {
 "casa": '<path d="M4 20V10l8-6 8 6v10"/><path d="M9 20v-6h6v6"/><path d="M2 11l10-7.5L22 11"/>',
 "pluma": '<path d="M20 4c-6 1-11 6-12 13l-2 3"/><path d="M8 17c4 0 8-2 10-6"/><path d="M4 20h9"/>',
 "sello": '<circle cx="12" cy="9" r="5"/><path d="M9 13.5 8 21l4-2 4 2-1-7.5"/>',
 "edificio": '<rect x="5" y="3" width="14" height="18"/><path d="M9 7h2M13 7h2M9 11h2M13 11h2M9 15h2M13 15h2M10 21v-3h4v3"/>',
 "documento": '<path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4M9 12h7M9 16h7"/>',
 "wa": '<path d="M12 3a9 9 0 0 0-7.8 13.5L3 21l4.6-1.2A9 9 0 1 0 12 3Z"/><path d="M8.5 8.6c.2-.5.5-.6.8-.6h.5c.2 0 .4 0 .6.5l.7 1.6c.1.2 0 .4-.1.6l-.5.6c-.1.2-.2.3 0 .6a6 6 0 0 0 2.9 2.6c.3.1.4.1.6-.1l.7-.8c.2-.2.4-.2.6-.1l1.5.7c.3.1.4.2.4.4 0 .6-.3 1.3-.9 1.6-.6.3-1.5.5-3.3-.3a9.4 9.4 0 0 1-4.3-4.3c-.6-1.3-.5-2.3.1-3Z" fill="currentColor" stroke="none"/>',
 "tel": '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
 "regalo": '<rect x="4" y="9" width="16" height="11"/><path d="M3 9h18v-2H3zM12 7v13"/><path d="M12 7c-2-3-5-3-5-1s3 1 5 1c2 0 5 1 5-1s-3-2-5 1"/>',
 "banco": '<path d="M3 9.5 12 4l9 5.5"/><path d="M5 10v7M9.5 10v7M14.5 10v7M19 10v7M3 20h18"/>',
 "hoja": '<path d="M5 19c0-8 5-14 15-14 0 10-6 15-14 15"/><path d="M5 19 13 11"/>',
 "intercambio": '<path d="M4 8h14l-3-3M20 16H6l3 3"/>',
 "llave": '<circle cx="8" cy="14" r="4"/><path d="M11 11l8-8M16 6l2 2M14 8l2 2"/>',
 "escudo": '<path d="M12 3 5 6v5c0 5 3 8 7 10 4-2 7-5 7-10V6z"/><path d="M9 12.5l2 2 4-4"/>',
 "lupa": '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5 5M8 10.5h5"/>',
 "avion": '<path d="M3 13l18-8-6 16-3-7z"/><path d="M12 14l3-3"/>',
 "auto": '<path d="M4 16v-4l2-5h12l2 5v4"/><path d="M3 16h18v2H3z"/><circle cx="7.5" cy="13" r="1"/><circle cx="16.5" cy="13" r="1"/>',
 "revocar": '<path d="M6 3h9l4 4v14H6z"/><path d="M9.5 11.5l5 5M14.5 11.5l-5 5"/>',
 "corazon": '<path d="M12 20s-7-4.5-7-10a4 4 0 0 1 7-2.5A4 4 0 0 1 19 10c0 5.5-7 10-7 10Z"/>',
 "familia": '<circle cx="8" cy="8" r="3"/><circle cx="17" cy="9" r="2.3"/><path d="M3 20c0-3.5 2.2-6 5-6s5 2.5 5 6M13.5 20c0-2.8 1.5-5 3.5-5s3.5 2.2 3.5 5"/>',
 "maletin": '<rect x="3" y="7" width="18" height="13"/><path d="M9 7V4h6v3M3 12h18"/>',
 "acta": '<path d="M6 3h12v18H6z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
 "check": '<path d="M6 3h9l4 4v14H6z"/><path d="M9 13.5l2 2 4.5-4.5"/>',
 "copia": '<rect x="8" y="8" width="12" height="13"/><path d="M5 16V4h11"/>',
 "ojo": '<path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12Z"/><circle cx="12" cy="12" r="2.8"/>',
 "sobre": '<rect x="3" y="6" width="18" height="13"/><path d="M3 7l9 6 9-6"/>',
 "libro": '<path d="M4 5c3-1 6-1 8 1 2-2 5-2 8-1v14c-3-1-6-1-8 1-2-2-5-2-8-1z"/><path d="M12 6v14"/>',
 "balanza": '<path d="M12 4v16M7 20h10M5 7h14"/><path d="M5 7l-3 6h6zM19 7l-3 6h6z"/>',
 "despido": '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.6 2.7-6.2 6-6.2s6 2.6 6 6.2M16 11h5"/>',
 "pin": '<path d="M12 21s-7-6.2-7-11a7 7 0 0 1 14 0c0 4.8-7 11-7 11Z"/><circle cx="12" cy="10" r="2.5"/>',
}
def icon(name, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>'

# Ícono para cada acto de la lista "Qué hacemos" (por palabra clave, en orden)
ACT_ICONS = [
    ("compraventa", "casa"), ("donaci", "regalo"), ("hipoteca", "banco"), ("usufructo", "hoja"),
    ("cesi", "intercambio"), ("propiedad horizontal", "edificio"), ("vivienda", "escudo"),
    ("estudio de t", "lupa"), ("revocaci", "revocar"), ("viaje", "avion"), ("manejo", "auto"),
    ("judiciales", "balanza"), ("poder", "pluma"), ("testamento", "sello"), ("autoprotecci", "corazon"),
    ("directivas", "corazon"), ("familiar", "familia"), ("constituci", "maletin"), ("estatuto", "acta"),
    ("constataci", "ojo"), ("llaves", "llave"), ("despido", "despido"), ("acta", "acta"), ("fideicomiso", "escudo"), ("fondo de comercio", "intercambio"), ("libros", "libro"),
    ("firma", "check"), ("copia", "copia"), ("constataci", "ojo"), ("notificaci", "sobre"),
    ("llaves", "llave"), ("legalizaci", "sello"),
]
def act_icon(texto):
    s = texto.lower()
    return next((ic for k, ic in ACT_ICONS if k in s), "documento")

def wa(text):
    return f"https://wa.me/{S['whatsapp_e164']}?text={urllib.parse.quote(text)}"

MAPS = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(S["mapa_query"])

def brand():
    return f'<a class="brand" href="/" aria-label="{e(S["nombre"])}, inicio"><b>ROJAS<i class="lis" aria-hidden="true"></i>SILVA</b><small>{e(S["bajada"])}</small></a>'

def jsonld_org():
    d = {
      "@context": "https://schema.org", "@type": "Notary", "@id": S["dominio"] + "/#escribania",
      "name": S["nombre_legal"], "url": S["dominio"] + "/", "logo": S["dominio"] + "/assets/img/sello-512.png", "image": S["dominio"] + "/assets/img/og.jpg",
      "telephone": S["telefono_fijo_e164"], "email": S["mail"], "foundingDate": S["fundacion"],
      "address": {"@type": "PostalAddress", "streetAddress": S["direccion"], "addressLocality": "San Juan",
                  "addressRegion": "San Juan", "addressCountry": "AR", **({"postalCode": S["cp"]} if S["cp"] else {})},
      "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
          "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
          "opens": S["horario_abre"], "closes": S["horario_cierra"]}],
      "areaServed": {"@type": "AdministrativeArea", "name": "Provincia de San Juan"},
      "employee": {"@type": "Person", "name": E["nombre"], "jobTitle": f'{E["cargo"]}, {S["registro"]}'},
      "contactPoint": {"@type": "ContactPoint", "contactType": "customer service",
                       "telephone": "+" + S["whatsapp_e164"], "availableLanguage": "es"},
      "sameAs": [S["instagram"]],
    }
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + "</script>"

def topbar_html():
    return f'''<div class="topbar"><div class="wrap">
  <div><span>{e(S['direccion'])}, {e(S['ciudad'])}</span><span class="hide-sm">{e(S['horario'])}</span></div>
  <div><span><a href="tel:{S['telefono_fijo_e164']}">{e(S['telefono_fijo'])}</a></span><span class="hide-sm"><a href="mailto:{S['mail']}">{e(S['mail'])}</a></span></div>
</div></div>
'''

def page(path, title, desc, body, extra_ld="", current="", home=False):
    canon = S["dominio"] + path
    TOPBAR = topbar_html()
    nav = [("/#nosotros", "Nosotros"), ("/#servicios", "Servicios"), ("/#como-trabajamos", "Cómo trabajamos"),
           ("/#escribana", "Escribana"), ("/#contacto", "Contacto")]
    navh = "".join(f'<li><a href="{h}"{" aria-current=\"page\"" if current == h else ""}>{t}</a></li>' for h, t in nav)
    return f"""<!DOCTYPE html>
<html lang="es-AR" class="no-js" data-wa="{S['whatsapp_e164']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website"><meta property="og:locale" content="es_AR">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{S['dominio']}/assets/img/og.jpg">
<meta name="theme-color" content="#0c2550">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/assets/img/favicon-192.png" sizes="192x192" type="image/png">
<link rel="icon" href="/assets/img/favicon-48.png" sizes="48x48" type="image/png">
<link rel="apple-touch-icon" href="/assets/img/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500&family=Source+Sans+3:wght@400;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/site.css?v={VER}">
{jsonld_org()}
{extra_ld}
</head>
<body{' class="home"' if home else ''}>
<a class="skip" href="#contenido">Saltar al contenido</a>
{'' if home else TOPBAR}
<header class="site"><div class="wrap">
  {brand()}
  <button class="menu-btn" aria-label="Abrir menú" aria-expanded="false" aria-controls="menu"><span></span><span></span><span></span></button>
  <nav class="main" id="menu" aria-label="Principal"><ul>{navh}</ul></nav>
</div></header>
<main id="contenido">
{body}
</main>
{footer()}
<nav class="mobile-bar" aria-label="Contacto rápido">
  <a href="tel:{S['telefono_fijo_e164']}">{icon('tel','')}Llamar</a>
  <a href="{wa('Hola, quiero hacer una consulta.')}" target="_blank" rel="noopener">{icon('wa','')}WhatsApp</a>
  <a href="{MAPS}" target="_blank" rel="noopener">{icon('pin','')}Cómo llegar</a>
</nav>
<a class="wa-float" href="{wa('Hola, quiero hacer una consulta.')}" target="_blank" rel="noopener" aria-label="Escribinos por WhatsApp">{icon('wa','')}</a>
<script src="/assets/js/site.js?v={VER}" defer></script>
</body>
</html>
"""

def footer():
    serv = "".join(f'<li><a href="/{s["slug"]}/">{e(s["titulo"])}</a></li>' for s in SERV)
    return f"""<footer class="site"><div class="wrap">
  <div class="cols">
    <div>{brand()}<p style="margin-top:22px;max-width:34ch">Escribanía en San Juan desde {S['fundacion']}. {e(S['registro'])}.</p></div>
    <div><h4>Servicios</h4><ul>{serv}</ul></div>
    <div><h4>Contacto</h4><ul>
      <li><a href="tel:{S['telefono_fijo_e164']}">{e(S['telefono_fijo'])}</a></li>
      <li><a href="{wa('Hola, quiero hacer una consulta.')}" target="_blank" rel="noopener">WhatsApp {e(S['whatsapp'])}</a></li>
      <li><a href="mailto:{S['mail']}">{e(S['mail'])}</a></li></ul></div>
    <div><h4>Oficina</h4><ul>
      <li><a href="{MAPS}" target="_blank" rel="noopener">{e(S['direccion'])}<br>{e(S['ciudad'])}</a></li>
      <li>{e(S['horario'])}</li>
      <li><a href="{S['instagram']}" target="_blank" rel="noopener">Instagram</a></li></ul></div>
  </div>
  <div class="legal"><span>© <span id="year">{datetime.date.today().year}</span> {e(S['nombre_legal'])}. Todos los derechos reservados.</span><span>{e(S['direccion'])}, {e(S['ciudad'])}</span></div>
</div></footer>"""

def img(name, alt, sizes="(max-width: 960px) 100vw, 50vw", eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img src="/assets/img/{name}-1600.webp" srcset="/assets/img/{name}-800.webp 800w, /assets/img/{name}-1600.webp 1600w" '
            f'sizes="{sizes}" alt="{e(alt)}" {load} decoding="async" width="1600" height="1067">')

# ---------------------------------------------------------------- portada
def home():
    servicios = "".join(f"""<a class="service reveal" href="/{s['slug']}/">{icon(s['icono'])}<h3>{e(s['titulo'])}</h3><p>{e(s['corto'])}</p><span class="more">Ver más</span></a>""" for s in SERV)
    opciones = "".join(f"<option>{e(s['titulo'])}</option>" for s in SERV)
    bio = "".join(f"<p>{e(p)}</p>" for p in E["bio"])
    anios = datetime.date.today().year - int(S["fundacion"])
    fotos = [("escribana-firmando", "La escribana revisando el protocolo"), ("firma", "Firma de una escritura"), ("biblioteca", "Biblioteca jurídica de la escribanía"),
             ("sala-reuniones", "Sala de reuniones"),
             ("mesa-lectura", "Mesa de trabajo"), ("placa", "Placa de la escribana en la entrada")]
    slides = "".join(f'<div class="slide{" on" if i == 0 else ""}" aria-hidden="{"false" if i == 0 else "true"}">' +
                     img(n, a, "100vw", eager=(i == 0)).replace(' loading="lazy"', ' loading="eager"' if i == 1 else ' loading="lazy"') + '</div>'
                     for i, (n, a) in enumerate(fotos))
    dots = "".join(f'<button type="button" role="tab" aria-label="Imagen {i+1}" aria-selected="{"true" if i == 0 else "false"}"></button>' for i in range(len(fotos)))
    body = f"""
<section class="hero" style="padding:0" aria-roledescription="carrusel" aria-label="Imágenes de la escribanía">
  <div class="slides">{slides}</div>
  <div class="wrap hero-inner">
    <div class="est"><span>Est.</span><img src="/assets/img/sello-320.webp" alt="Sello Rojas Silva" width="160" height="160"><span>{S['fundacion']}</span></div>
    <h1>Rojas <span>–</span> Silva</h1>
    <p class="tag">Escribanía en San Juan · {e(S['registro'])}</p>
    <div class="actions">
      <a class="call" href="tel:+{S['whatsapp_e164']}"><em>Llamanos</em> +54 9 {e(S['whatsapp'])}</a>
      <a class="btn btn-light" href="{wa('Hola, quiero hacer una consulta.')}" target="_blank" rel="noopener">{icon('wa','')}WhatsApp</a>
    </div>
  </div>
  <div class="slide-ctrl"><div class="dots" role="tablist" aria-label="Elegir imagen">{dots}</div>
    <button type="button" class="pause" aria-label="Pausar presentación" aria-pressed="false"><span></span></button></div>
</section>

<section class="tight bg-paper" aria-label="Por qué elegirnos"><div class="wrap grid-3">
  <div class="pillar reveal"><span class="num">I</span><h3>Respuesta ágil</h3><p>Las decisiones no admiten demora. Respondemos rápido y te decimos desde el primer contacto qué necesitás y cuánto cuesta.</p><a href="#contacto">Consultanos</a></div>
  <div class="pillar reveal"><span class="num">II</span><h3>Fe pública con trayectoria</h3><p>Una escribanía con más de cinco décadas en San Juan. La seriedad y el cuidado en cada acto son innegociables.</p><a href="#escribana">Conocenos</a></div>
  <div class="pillar reveal"><span class="num">III</span><h3>Mirada integral</h3><p>Cada operación tiene aristas jurídicas, impositivas y familiares. Las miramos en conjunto para que el acto sea equilibrado y seguro.</p><a href="#servicios">Ver servicios</a></div>
</div></section>

<section id="nosotros"><div class="wrap grid-2">
  <div class="reveal">
    <div class="eyebrow">Sobre nosotros</div>
    <h2>Una escribanía de San Juan, desde {S['fundacion']}.</h2>
    <p class="lead">Fundada por el escribano Rojas Silva, la escribanía se ha destacado por su excelencia en el asesoramiento notarial a familias y empresas de la provincia.</p>
    <p>Hoy, a cargo de la escribana {e(E['nombre'])}, titular del {e(S['registro'])}, seguimos trabajando con la misma premisa: que nuestros clientes concreten sus objetivos con la mayor facilidad, en el menor tiempo posible y con la tranquilidad de que todo quedó bien hecho.</p>
    <div class="stat-row">
      <div class="stat"><b>{S['fundacion']}</b><span>Año de fundación</span></div>
      <div class="stat"><b>+{anios // 10 * 10}</b><span>Años de trayectoria</span></div>
      <div class="stat"><b>N.º 46</b><span>Registro notarial</span></div>
    </div>
  </div>
  <div class="photo reveal">{img('oficina','Oficina de la escribanía en calle Alem, San Juan')}</div>
</div></section>

<section class="bg-navy"><div class="wrap">
  <div class="grid-2" style="align-items:start">
    <div class="reveal"><div class="eyebrow">Nuestra filosofía</div><h2>Facilitar la vida de quienes confían en nosotros.</h2>
      <p class="lead">Nos avalan nuestra trayectoria y nuestra dedicación al detalle. Nuestro compromiso con el derecho y con valores firmes es lo que nos distingue.</p></div>
    <div class="reveal">
      <div class="value"><h3>Experiencia</h3><p>Más de cinco décadas de labor notarial en la Provincia de San Juan.</p></div>
      <div class="value"><h3>Confianza</h3><p>La reputación del estudio se construyó acto por acto, con convicciones firmes.</p></div>
      <div class="value"><h3>Excelencia</h3><p>Buscamos hacer cada trabajo de la mejor manera posible, con eficiencia y sin perder el perfeccionismo.</p></div>
      <div class="value"><h3>Atención personalizada</h3><p>Escuchamos y atendemos las necesidades particulares de cada cliente.</p></div>
    </div>
  </div>
</div></section>

<section id="servicios" class="bg-paper"><div class="wrap">
  <div class="center reveal"><div class="eyebrow">Servicios</div><h2>¿En qué te podemos ayudar?</h2>
  <p class="lead">Intervenimos en los actos más importantes de la vida de las personas y de las empresas.</p></div>
  <div class="services">{servicios}<a class="service reveal" href="{wa('Hola, quiero consultar por un trámite.')}" target="_blank" rel="noopener" style="background:var(--navy-ink);color:#d9deea">{icon('wa')}<h3 style="color:#fff">¿No encontrás tu trámite?</h3><p style="color:#c5cbdb">Escribinos y te orientamos sobre el acto que necesitás.</p><span class="more" style="color:#e3cf9f">Consultar</span></a></div>
</div></section>

<section id="como-trabajamos"><div class="wrap">
  <div class="reveal"><div class="eyebrow">Cómo trabajamos</div><h2>Un proceso claro, de principio a fin.</h2></div>
  <ol class="steps">
    <li class="reveal"><h3>Consulta</h3><p>Nos escribís por WhatsApp, mail o teléfono contándonos qué necesitás.</p></li>
    <li class="reveal"><h3>Presupuesto</h3><p>Te enviamos un presupuesto con honorarios, impuestos y gastos detallados por separado.</p></li>
    <li class="reveal"><h3>Documentación</h3><p>Te indicamos qué reunir, estudiamos los antecedentes y pedimos los certificados.</p></li>
    <li class="reveal"><h3>Firma</h3><p>Coordinamos el día y la hora de la firma, en nuestra oficina.</p></li>
    <li class="reveal"><h3>Inscripción y entrega</h3><p>Inscribimos donde corresponde, te mantenemos al tanto del estado y te entregamos la documentación.</p></li>
  </ol>
</div></section>

<section id="escribana" class="bg-stone"><div class="wrap profile">
  <div class="photo reveal"><img src="/assets/img/mariana-rojas-claria.webp" alt="Escribana {e(E['nombre'])}" loading="lazy" width="640" height="800"></div>
  <div class="reveal"><div class="eyebrow">La escribana</div><h2>{e(E['nombre'])}</h2><div class="role">{e(E['cargo'])} · {e(S['registro'])}</div>{bio}
  <a class="btn btn-ghost" href="#contacto" style="margin-top:12px">Coordinar una reunión</a></div>
</div></section>

<section id="contacto" class="bg-paper"><div class="wrap">
  <div class="reveal"><div class="eyebrow">Contacto</div><h2>Hablemos.</h2><p class="lead">Contanos qué necesitás y te respondemos a la brevedad.</p></div>
  <div class="contact-grid" style="margin-top:44px">
    <form class="consulta reveal" data-mail="{S['mail']}" novalidate>
      <div class="row"><div class="f"><label for="nombre">Nombre</label><input id="nombre" name="nombre" autocomplete="name" required></div>
      <div class="f"><label for="telefono">Teléfono</label><input id="telefono" name="telefono" type="tel" autocomplete="tel"></div></div>
      <div class="f"><label for="tramite">Trámite</label><select id="tramite" name="tramite"><option value="">Elegí una opción</option>{opciones}<option>Otro</option></select></div>
      <div class="f"><label for="mensaje">Mensaje</label><textarea id="mensaje" name="mensaje" required></textarea></div>
      <div style="display:flex;gap:12px;flex-wrap:wrap"><button class="btn btn-primary" type="submit" value="wa">{icon('wa','')}Enviar por WhatsApp</button>
      <button class="btn btn-ghost" type="submit" value="mail">Enviar por mail</button></div>
      <p class="note">El mensaje se abre en tu WhatsApp o en tu correo, listo para enviar. No guardamos tus datos en este sitio.</p>
    </form>
    <div class="info reveal">
      <dl>
        <div><dt>Oficina</dt><dd><a href="{MAPS}" target="_blank" rel="noopener">{e(S['direccion'])}, {e(S['ciudad'])}</a></dd></div>
        <div><dt>Teléfono fijo</dt><dd><a href="tel:{S['telefono_fijo_e164']}">{e(S['telefono_fijo'])}</a></dd></div>
        <div><dt>WhatsApp</dt><dd><a href="{wa('Hola, quiero hacer una consulta.')}" target="_blank" rel="noopener">{e(S['whatsapp'])}</a></dd></div>
        <div><dt>Mail</dt><dd><a href="mailto:{S['mail']}">{e(S['mail'])}</a></dd></div>
        <div><dt>Horario</dt><dd>{e(S['horario'])}</dd></div>
      </dl>
      <div class="map"><iframe title="Mapa: {e(S['direccion'])}, San Juan" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q={urllib.parse.quote(S['mapa_query'])}&output=embed"></iframe></div>
    </div>
  </div>
</div></section>
"""
    title = f"{S['nombre_legal']} · Escribanía en San Juan desde {S['fundacion']}"
    desc = (f"Escribanía en San Juan, {S['registro']}. Escrituras, poderes, testamentos, sociedades y certificaciones. "
            f"Consultas por WhatsApp. {S['horario']}.")
    return page("/", title, desc, body, home=True)

# ---------------------------------------------------------------- servicios
def checklist_html(s):
    ck = s.get("checklist")
    if not ck: return ""
    fs = ""
    for q in ck["preguntas"]:
        ops = "".join(f'<label><input type="{q["tipo"]}" name="{q["name"]}" value="{v}"{" checked" if q["tipo"]=="radio" and i==0 else ""}><span>{e(t)}</span></label>' for i, (v, t) in enumerate(q["opciones"]))
        fs += f'<fieldset><legend>{e(q["legend"])}</legend><div class="opt">{ops}</div></fieldset>'
    data = json.dumps({"tramite": ck["tramite"], "base": ck["base"], "extra": ck["extra"]}, ensure_ascii=False)
    return f"""<h2 style="font-size:2rem;margin-top:10px">¿Qué necesito?</h2>
<div class="checklist" id="ck-{s['slug']}" data-list="data-{s['slug']}">
  {fs}
  <h3 style="font-size:1.3rem">Documentación a reunir</h3>
  <ul class="items"></ul>
  <div class="actions"><button type="button" class="btn btn-primary" data-send>{icon('wa','')}Enviar esta lista por WhatsApp</button>
  <button type="button" class="btn btn-ghost" data-print>Imprimir</button></div>
  <p class="meta">Lista orientativa. La documentación definitiva se confirma en la consulta, según cada caso.</p>
</div>
<script type="application/json" id="data-{s['slug']}">{data}</script>"""

def service_page(s):
    EXPL = C.get("explicaciones_actos", {})
    actos = "".join(
        (f'<li><details><summary>{icon(act_icon(a), "act-ico")}<span>{e(a)}</span></summary><p>{e(EXPL[a])}</p></details></li>'
         if a in EXPL else f"<li>{icon(act_icon(a), 'act-ico')}<span>{e(a)}</span></li>")
        for a in s["actos"])
    faqs = "".join(f'<details class="faq"><summary>{e(q)}</summary><div><p>{e(a)}</p></div></details>' for q, a in s.get("faq", []))
    otros = "".join(f'<li><a href="/{o["slug"]}/">{e(o["titulo"])}</a></li>' for o in SERV if o is not s)
    body = f"""
<div class="page-head"><div class="wrap">
  <nav class="crumbs" aria-label="Ruta"><a href="/">Inicio</a> / <a href="/#servicios">Servicios</a> / {e(s['titulo'])}</nav>
  <div class="eyebrow">Servicios notariales</div><h1>{e(s['titulo'])}</h1><p>{e(s['intro'])}</p>
</div></div>
<section><div class="wrap layout">
  <div>
    <h2 style="font-size:2rem">Qué hacemos</h2>
    <ul class="acts">{actos}</ul>
    {checklist_html(s)}
    {'<h2 style="font-size:2rem;margin-top:10px">Preguntas frecuentes</h2>' + faqs if faqs else ''}
  </div>
  <aside class="cta">
    <h3>¿Lo hablamos?</h3>
    <p>Escribinos y te respondemos con los pasos a seguir y el presupuesto detallado.</p>
    <a class="btn btn-primary" href="{wa(s['whatsapp'])}" target="_blank" rel="noopener">{icon('wa','')}WhatsApp</a>
    <a class="btn btn-ghost" href="tel:{S['telefono_fijo_e164']}">Llamar {e(S['telefono_fijo'])}</a>
    <hr class="rule"><h4 style="font:600 .74rem/1 var(--sans);letter-spacing:.2em;text-transform:uppercase;color:var(--gold)">Otros servicios</h4>
    <ul style="padding-left:18px;margin:12px 0 0">{otros}</ul>
  </aside>
</div></section>"""
    ld = {"@context": "https://schema.org", "@type": "Service", "name": s["titulo"], "serviceType": s["titulo"],
          "provider": {"@id": S["dominio"] + "/#escribania"}, "areaServed": "Provincia de San Juan",
          "url": f"{S['dominio']}/{s['slug']}/"}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Inicio", "item": S["dominio"] + "/"},
        {"@type": "ListItem", "position": 2, "name": s["titulo"], "item": f"{S['dominio']}/{s['slug']}/"}]}
    extra = "".join('<script type="application/ld+json">' + json.dumps(x, ensure_ascii=False) + "</script>" for x in (ld, crumbs))
    return page(f"/{s['slug']}/", f"{s['titulo_seo']} · {S['nombre_legal']}", s["descripcion_seo"], body, extra)

def not_found():
    body = f"""<div class="page-head"><div class="wrap"><div class="eyebrow">Error 404</div><h1>No encontramos esta página.</h1>
<p>Puede que el enlace haya cambiado con la renovación del sitio.</p><p style="margin-top:24px"><a class="btn btn-light" href="/">Ir al inicio</a></p></div></div>"""
    return page("/404.html", f"Página no encontrada · {S['nombre_legal']}", "Página no encontrada.", body)

FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="8" fill="#0c2550"/><circle cx="32" cy="32" r="25" fill="none" stroke="#b08d4a" stroke-width="1.5"/><text x="32" y="42" text-anchor="middle" font-family="Georgia,serif" font-size="27" fill="#fff">RS</text></svg>"""

def build():
    if OUT.exists(): shutil.rmtree(OUT)
    (OUT).mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets")
    (OUT / "assets/img/favicon.svg").write_text(FAVICON, encoding="utf-8")
    shutil.move(str(OUT / "assets/favicon.ico"), str(OUT / "favicon.ico"))  # Google busca /favicon.ico en la raíz
    (OUT / "index.html").write_text(home(), encoding="utf-8")
    for s in SERV:
        d = OUT / s["slug"]; d.mkdir()
        (d / "index.html").write_text(service_page(s), encoding="utf-8")
    (OUT / "404.html").write_text(not_found(), encoding="utf-8")
    today = datetime.date.today().isoformat()
    urls = ["/"] + [f"/{s['slug']}/" for s in SERV]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"  <url><loc>{S['dominio']}{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {S['dominio']}/sitemap.xml\n", encoding="utf-8")
    (OUT / "CNAME").write_text(S["dominio"].split("//")[1] + "\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"OK: {len(urls)} páginas en {OUT}")

if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        import http.server, functools
        h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print("http://localhost:8765"); http.server.ThreadingHTTPServer(("127.0.0.1", 8765), h).serve_forever()
