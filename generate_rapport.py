#!/usr/bin/env python3
"""Génère le rapport de stage en format Word (.docx) - AI Marketplace."""

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

doc = Document()

# ─── Styles ─────────────────────────────────────────────────────────────
style = doc.styles['Normal']
font = style.font
font.name = 'Calibri'
font.size = Pt(11)
style.paragraph_format.space_after = Pt(6)
style.paragraph_format.line_spacing = 1.15

# Heading styles
for level in range(1, 4):
    heading_style = doc.styles[f'Heading {level}']
    heading_style.font.color.rgb = RGBColor(0x1E, 0x40, 0xAF)  # Indigo
    heading_style.font.bold = True
    if level == 1:
        heading_style.font.size = Pt(18)
        heading_style.paragraph_format.space_before = Pt(24)
        heading_style.paragraph_format.space_after = Pt(12)
    elif level == 2:
        heading_style.font.size = Pt(14)
        heading_style.paragraph_format.space_before = Pt(18)
        heading_style.paragraph_format.space_after = Pt(8)
    else:
        heading_style.font.size = Pt(12)
        heading_style.paragraph_format.space_before = Pt(12)
        heading_style.paragraph_format.space_after = Pt(6)

# Helper to add code blocks
def add_code_block(doc, code_text):
    """Add a monospace code block with grey background."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.left_indent = Cm(1)
    # Shading
    shading = OxmlElement('w:shd')
    shading.set(qn('w:fill'), 'F3F4F6')
    shading.set(qn('w:val'), 'clear')
    p._element.get_or_add_pPr().append(shading)
    run = p.add_run(code_text)
    run.font.name = 'Consolas'
    run.font.size = Pt(9)
    return p

def add_bullet(doc, text, bold_prefix=None):
    """Add a bullet point, optionally with a bold prefix."""
    p = doc.add_paragraph(style='List Bullet')
    if bold_prefix:
        run_b = p.add_run(bold_prefix)
        run_b.bold = True
        p.add_run(text)
    else:
        p.add_run(text)
    return p

# ═══════════════════════════════════════════════════════════════════════
# PAGE DE GARDE
# ═══════════════════════════════════════════════════════════════════════
for _ in range(6):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('RAPPORT DE STAGE')
run.bold = True
run.font.size = Pt(28)
run.font.color.rgb = RGBColor(0x1E, 0x40, 0xAF)

doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('Développement d\'une Plateforme')
run.font.size = Pt(18)
run.font.color.rgb = RGBColor(0x37, 0x41, 0x51)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('de Marketplace IA')
run.font.size = Pt(18)
run.font.color.rgb = RGBColor(0x37, 0x41, 0x51)

doc.add_paragraph()
doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('AI Marketplace — Plateforme Full-Stack Dockerisée')
run.font.size = Pt(14)
run.font.italic = True
run.font.color.rgb = RGBColor(0x6B, 0x72, 0x80)

doc.add_paragraph()
doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('Période : 3 Mois (Février – Avril 2026)')
run.font.size = Pt(12)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = p.add_run('Encadrant : Équipe PFE')
run.font.size = Pt(12)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
# REMERCIEMENTS
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('Remerciements', level=1)

doc.add_paragraph(
    'Je tiens à exprimer ma sincère gratitude à toutes les personnes qui ont contribué '
    'au bon déroulement de ce stage et à l\'élaboration de ce rapport.'
)

doc.add_paragraph(
    'Je remercie tout particulièrement mon encadrant pour sa disponibilité, ses conseils '
    'avisés et la confiance qu\'il m\'a accordée tout au long de ce projet. Ses orientations '
    'techniques et méthodologiques ont été déterminantes dans la réussite de ce travail.'
)

doc.add_paragraph(
    'Je remercie également l\'ensemble de l\'équipe pédagogique pour la qualité de la formation '
    'dispensée, qui m\'a permis d\'aborder ce projet avec les compétences nécessaires.'
)

doc.add_paragraph(
    'Enfin, je remercie ma famille et mes proches pour leur soutien constant et leurs encouragements.'
)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
# INTRODUCTION
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('Introduction', level=1)

doc.add_paragraph(
    'Dans le cadre de ma formation en génie logiciel, j\'ai réalisé un stage de trois mois '
    'portant sur la conception et le développement d\'une plateforme de marketplace dédiée '
    'aux modèles d\'intelligence artificielle. Ce projet, baptisé "AI Marketplace", vise à '
    'créer un écosystème complet où les data scientists et développeurs peuvent publier, '
    'partager et monétiser leurs modèles d\'IA, tandis que les utilisateurs peuvent les '
    'découvrir, les tester et les acquérir.'
)

doc.add_paragraph(
    'Le projet se distingue par son architecture full-stack moderne reposant sur des technologies '
    'de pointe : Next.js 14 pour le frontend, FastAPI pour le backend, PostgreSQL comme base de '
    'données relationnelle, Redis pour le cache, et Docker pour la conteneurisation complète '
    'de l\'application. L\'intégration d\'un bac à sable (sandbox) interactif permet aux '
    'utilisateurs de tester les modèles d\'IA avant achat, une fonctionnalité clé de la plateforme.'
)

doc.add_paragraph(
    'Ce rapport détaille les différentes phases de développement réparties sur trois mois, '
    'en mettant l\'accent sur les choix technologiques effectués, l\'architecture mise en place, '
    'et les étapes précises de configuration et de déploiement via Docker. Chaque étape est '
    'documentée avec les commandes exactes et les configurations nécessaires pour reproduire '
    'l\'environnement de développement.'
)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
# CHAPITRE 1 : ARCHITECTURE ET TECHNOLOGIES
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('Chapitre 1 : Architecture Globale et Choix Technologiques', level=1)

doc.add_heading('1.1 Vue d\'ensemble de l\'architecture', level=2)

doc.add_paragraph(
    'L\'application AI Marketplace suit une architecture en micro-services légers, '
    'orchestrée par Docker Compose avec cinq services conteneurisés. Un reverse proxy '
    'Nginx sert de point d\'entrée unique et route les requêtes vers le frontend Next.js '
    'ou le backend FastAPI selon le chemin URL.'
)

doc.add_paragraph(
    'L\'architecture se compose des services suivants :'
)
add_bullet(doc, 'Nginx (Port 80) — Reverse proxy, gestion du caching, compression GZip, routage des requêtes')
add_bullet(doc, 'Frontend Next.js 14 (Port 3000, interne) — Interface utilisateur React avec App Router, Tailwind CSS')
add_bullet(doc, 'Backend FastAPI (Port 8000, interne) — API REST avec JWT, rate limiting, sandbox Docker')
add_bullet(doc, 'PostgreSQL 16 (Port 5432, interne) — Base de données relationnelle avec SQLAlchemy async')
add_bullet(doc, 'Redis 7 (Port 6379, interne) — Cache, rate limiting, sessions utilisateur')

doc.add_heading('1.2 Stack technologique détaillée', level=2)

doc.add_heading('1.2.1 Backend — FastAPI (Python 3.12)', level=3)
add_bullet(doc, 'FastAPI 0.110 — Framework API REST asynchrone haute performance')
add_bullet(doc, 'SQLAlchemy 2.0 — ORM asynchrone avec driver asyncpg pour PostgreSQL')
add_bullet(doc, 'Pydantic v2 — Validation de données et sérialisation')
add_bullet(doc, 'python-jose + Passlib — Authentification JWT (access/refresh tokens) avec hachage bcrypt')
add_bullet(doc, 'SlowAPI — Rate limiting (200 requêtes/minute par IP)')
add_bullet(doc, 'Stripe SDK 10.12 — Intégration de paiement (achat et location de modèles)')
add_bullet(doc, 'SMTP via Gmail — Envoi d\'emails de vérification et réinitialisation de mot de passe')

doc.add_heading('1.2.2 Frontend — Next.js 14 (React 18)', level=3)
add_bullet(doc, 'Next.js 14 App Router — Rendu côté serveur (SSR) et génération statique')
add_bullet(doc, 'TypeScript strict — Typage complet de l\'application')
add_bullet(doc, 'Tailwind CSS 3.4 — Design system personnalisé avec thème sombre "Indigo"')
add_bullet(doc, 'Framer Motion 11 — Animations fluides (hero, cartes, transitions de pages)')
add_bullet(doc, 'Zustand 4.5 — Gestion d\'état légère pour l\'authentification')
add_bullet(doc, 'Axios avec intercepteur JWT — Rafraîchissement automatique des tokens')
add_bullet(doc, 'Radix UI — Composants accessibles (Dialog, Dropdown, Tabs, Toast, etc.)')
add_bullet(doc, 'Recharts 2.12 — Graphiques pour le tableau de bord administrateur')
add_bullet(doc, 'React Hook Form + Zod — Formulaires avec validation type-safe')

doc.add_heading('1.2.3 Infrastructure et DevOps', level=3)
add_bullet(doc, 'Docker + Docker Compose — Conteneurisation de tous les services')
add_bullet(doc, 'Nginx 1.25 Alpine — Reverse proxy avec configuration de streaming pour gros fichiers')
add_bullet(doc, 'GitHub Actions — Pipeline CI/CD : lint, tests, build, push Docker images vers GHCR')
add_bullet(doc, 'Docker-in-Docker — Le backend intègre Docker CLI + BuildX pour le sandbox')
add_bullet(doc, 'Volumes Docker — Persistance des données PostgreSQL et des uploads')

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
# CHAPITRE 2 : MOIS 1 — FONDATIONS (SEMAINES 1-4)
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('Chapitre 2 : Mois 1 — Mise en Place des Fondations', level=1)

doc.add_paragraph(
    'Le premier mois du stage a été consacré à la mise en place de l\'environnement de développement, '
    'la configuration des services Docker, la conception de la base de données, et le démarrage du '
    'backend FastAPI avec les premières routes d\'API.'
)

doc.add_heading('2.1 Semaine 1 — Configuration de l\'environnement Docker', level=2)

doc.add_paragraph(
    'La première étape cruciale du projet a été la conteneurisation de l\'ensemble des services '
    'via Docker Compose. Cette approche garantit un environnement de développement identique pour '
    'tous les membres de l\'équipe et simplifie le déploiement.'
)

doc.add_heading('2.1.1 Structure du fichier docker-compose.yml', level=3)

doc.add_paragraph(
    'Le fichier docker-compose.yml se situe à la racine du projet (C:\\...\\project\\docker-compose.yml). '
    'Il définit les cinq services interconnectés. Voici sa structure détaillée :'
)

add_code_block(doc, 'project/')
add_code_block(doc, '├── docker-compose.yml    ← Fichier principal d\'orchestration')
add_code_block(doc, '├── .env                  ← Variables d\'environnement')
add_code_block(doc, '├── backend/Dockerfile    ← Dockerfile du backend FastAPI')
add_code_block(doc, '├── frontend/Dockerfile   ← Dockerfile du frontend Next.js')
add_code_block(doc, '└── nginx/nginx.conf      ← Configuration Nginx')

doc.add_paragraph('Le service PostgreSQL est configuré comme suit :')

add_code_block(doc, '''services:
  db:
    image: postgres:16-alpine
    container_name: ai_marketplace_db
    restart: unless-stopped
    env_file: .env
    environment:
      POSTGRES_USER: ${POSTGRES_USER}
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
      POSTGRES_DB: ${POSTGRES_DB}
    volumes:
      - pgdata:/var/lib/postgresql/data
      - ./backend/init.sql:/docker-entrypoint-initdb.d/init.sql
    networks:
      - internal
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER} -d ${POSTGRES_DB}"]
      interval: 10s
      timeout: 5s
      retries: 5''')

doc.add_paragraph('Le service Redis est configuré avec authentification par mot de passe :')

add_code_block(doc, '''  redis:
    image: redis:7-alpine
    container_name: ai_marketplace_redis
    restart: unless-stopped
    command: redis-server --requirepass ${REDIS_PASSWORD}
    networks:
      - internal
    healthcheck:
      test: ["CMD", "redis-cli", "-a", "${REDIS_PASSWORD}", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5''')

doc.add_heading('2.1.2 Emplacement et configuration du fichier .env', level=3)

doc.add_paragraph(
    'Le fichier .env est placé à la racine du projet, au même niveau que docker-compose.yml. '
    'Il contient toutes les variables d\'environnement sensibles utilisées par les services :'
)

add_code_block(doc, '''# Base de données
POSTGRES_USER=aimarket
POSTGRES_PASSWORD=StrongPass@2026
POSTGRES_DB=aimarketplace
DATABASE_URL=postgresql+asyncpg://aimarket:StrongPass%402026@db:5432/aimarketplace

# Redis
REDIS_PASSWORD=RedisPass@2026
REDIS_URL=redis://:RedisPass%402026@redis:6379/0

# JWT
SECRET_KEY=super-secret-jwt-key-change-in-production-2026
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_DAYS=30

# Frontend
NEXT_PUBLIC_API_URL=/api
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_test_...

# Stripe (mode sandbox)
STRIPE_SECRET_KEY=sk_test_...
STRIPE_PUBLISHABLE_KEY=pk_test_...

# Email SMTP
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=...
SMTP_PASS=...''')

doc.add_paragraph(
    'Remarque importante : le symbole @ dans les mots de passe doit être encodé en %40 dans '
    'les URLs de connexion pour respecter le format URI.'
)

doc.add_heading('2.2 Semaine 2 — Démarrage des services et base de données', level=2)

doc.add_heading('2.2.1 Commande de lancement initial', level=3)

doc.add_paragraph(
    'Pour lancer l\'ensemble des services pour la première fois, on utilise la commande suivante '
    'depuis la racine du projet :'
)

add_code_block(doc, 'docker compose up --build')

doc.add_paragraph(
    'L\'option --build force la reconstruction des images Docker pour le backend et le frontend. '
    'Cette commande doit être exécutée à chaque modification des Dockerfiles ou des dépendances. '
    'Pour un lancement en arrière-plan (mode détaché), on ajoute l\'option -d :'
)

add_code_block(doc, 'docker compose up -d --build')

doc.add_heading('2.2.2 Conception du schéma de base de données', level=3)

doc.add_paragraph(
    'Le backend utilise SQLAlchemy avec le driver asynchrone asyncpg. Au démarrage, la fonction '
    'create_tables() est appelée automatiquement dans le lifespan de FastAPI pour créer les tables '
    'manquantes. Le système inclut des migrations sécurisées (ADD COLUMN IF NOT EXISTS) pour les '
    'évolutions de schéma.'
)

doc.add_paragraph('Les tables principales créées sont :')
add_bullet(doc, 'users — Utilisateurs avec rôles (user, developer, admin), email, mot de passe hashé')
add_bullet(doc, 'ai_models — Modèles IA avec catégorie, tags, prix, licence, tag d\'image Docker')
add_bullet(doc, 'purchases — Achats et locations de modèles, clés de licence, statut Stripe')
add_bullet(doc, 'reviews — Avis et notes (1-5 étoiles) sur les modèles')
add_bullet(doc, 'notifications — Notifications utilisateur (tests, approbations, rejets)')
add_bullet(doc, 'wishlists — Liste de souhaits des utilisateurs')
add_bullet(doc, 'reports — Signalements de modèles/utilisateurs (spam, copyright, malware...)')
add_bullet(doc, 'upload_history — Historique des tests Docker des uploads développeurs')
add_bullet(doc, 'sandbox_usage — Suivi des essais gratuits du bac à sable')

doc.add_paragraph(
    'Toutes les tables utilisent des UUID comme clés primaires, assurant une scalabilité optimale. '
    'Le seed automatique (backend/seed.py) insère des données de démonstration : 3 utilisateurs '
    '(admin, développeur, utilisateur) et 8 modèles IA couvrant les catégories NLP, vision, audio, '
    'code et données.'
)

doc.add_heading('2.3 Semaines 3-4 — Développement du Backend FastAPI', level=2)

doc.add_paragraph(
    'La seconde moitié du premier mois a été consacrée au développement du backend avec FastAPI. '
    'Le fichier principal main.py configure l\'application avec les middlewares essentiels :'
)

add_code_block(doc, '''from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler

@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_tables()
    import seed as seed_module
    await seed_module.seed()
    yield

app = FastAPI(
    title="AI Marketplace",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
app.add_middleware(CORSMiddleware, allow_origins=settings.origins, ...)
app.add_middleware(GZipMiddleware, minimum_size=1000)''')

doc.add_paragraph('Les modules de routage développés durant ce mois incluent :')
add_bullet(doc, 'auth.py — Enregistrement, connexion, rafraîchissement de token, vérification email')
add_bullet(doc, 'models.py — Catalogue public : liste paginée, filtres, recherche, modèles en vedette')
add_bullet(doc, 'users.py — Profil utilisateur et mise à jour des informations personnelles')
add_bullet(doc, 'developer.py — Upload de modèles avec Dockerfile, gestion des modèles du développeur')

doc.add_paragraph(
    'Le système d\'authentification JWT a été implémenté avec deux types de tokens : access token '
    '(durée de vie 60 minutes) et refresh token (durée de vie 30 jours). Les rôles (user, developer, '
    'admin) sont vérifiés via des dépendances FastAPI personnalisées.'
)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
# CHAPITRE 3 : MOIS 2 — FONCTIONNALITÉS CLÉS (SEMAINES 5-8)
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('Chapitre 3 : Mois 2 — Développement des Fonctionnalités Clés', level=1)

doc.add_paragraph(
    'Le deuxième mois a été dédié au développement du frontend Next.js, à l\'intégration '
    'des services de sandbox Docker, et à la mise en place du système de paiement Stripe.'
)

doc.add_heading('3.1 Semaine 5 — Démarrage du Frontend Next.js', level=2)

doc.add_heading('3.1.1 Dockerfile du Frontend (Multi-stage Build)', level=3)

doc.add_paragraph(
    'Le Dockerfile du frontend utilise une construction multi-étapes (multi-stage build) pour '
    'optimiser la taille de l\'image finale. Il se situe dans le dossier frontend/Dockerfile :'
)

add_code_block(doc, '''# Étape 1 : Dependencies
FROM node:20-alpine AS deps
WORKDIR /app
COPY package.json ./
RUN npm install

# Étape 2 : Builder
FROM node:20-alpine AS builder
COPY --from=deps /app/node_modules ./node_modules
COPY . .
ARG NEXT_PUBLIC_API_URL=/api
ARG NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY
ENV NEXT_PUBLIC_API_URL=${NEXT_PUBLIC_API_URL}
ENV NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=${NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY}
RUN npm run build

# Étape 3 : Runner (production)
FROM node:20-alpine AS runner
ENV NODE_ENV=production
RUN addgroup --system --gid 1001 nodejs
RUN adduser --system --uid 1001 nextjs
COPY --from=builder /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static
USER nextjs
EXPOSE 3000
CMD ["node", "server.js"]''')

doc.add_paragraph(
    'Les variables d\'environnement NEXT_PUBLIC_API_URL et NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY '
    'sont injectées au moment du build via les arguments --build-arg dans docker-compose.yml. '
    'Elles sont préfixées NEXT_PUBLIC_ pour être exposées au navigateur côté client.'
)

doc.add_heading('3.1.2 Structure du projet Next.js', level=3)

doc.add_paragraph(
    'Le frontend suit le modèle App Router de Next.js 14, organisé par fonctionnalités :'
)

add_code_block(doc, '''frontend/src/app/
├── page.tsx              # Page d'accueil (Hero, stats, modèles en vedette)
├── layout.tsx            # Layout racine (thème sombre, LayoutShell)
├── marketplace/          # Catalogue de modèles (recherche, filtres, tri)
├── sandbox/              # Bac à sable interactif pour tester les modèles
├── auth/                 # Pages de connexion et inscription
├── dashboard/            # Tableau de bord utilisateur
├── developer/            # Portail développeur (upload, gestion)
├── admin/                # Console administrateur
├── pricing/              # Plans tarifaires
├── library/              # Bibliothèque de modèles achetés
├── wishlist/             # Liste de souhaits
├── cart/                 # Panier d'achat
├── profile/              # Paramètres du profil
├── notifications/        # Centre de notifications
└── docs/                 # Documentation''')

doc.add_heading('3.2 Semaines 6-7 — Service Sandbox Docker et Test Automatisé', level=2)

doc.add_heading('3.2.1 Fonctionnement du Bac à Sable (Sandbox)', level=3)

doc.add_paragraph(
    'Le bac à sable est une fonctionnalité centrale de la plateforme. Il permet aux utilisateurs '
    'de tester un modèle d\'IA directement dans leur navigateur avant de l\'acheter. Techniquement, '
    'le service sandbox_runner.py du backend exécute le conteneur Docker du modèle avec des '
    'entrées fournies par l\'utilisateur.'
)

doc.add_paragraph(
    'Le protocole de communication entre la plateforme et les conteneurs de modèles est le suivant :'
)

add_code_block(doc, '''Protocole Sandbox :
  Entrée  → /sandbox/input.txt (dans le conteneur)
  Sortie  → /sandbox/output/
  Formats supportés :
    .txt, .json, .md           → texte
    .png, .jpg, .gif, .svg     → image
    .wav, .mp3, .ogg           → audio
    .csv                       → CSV
    .xlsx, .xls                → Excel
    .pdf                       → PDF
    .joblib, .pkl, .h5, .pt    → fichier binaire
  Timeout : 120 secondes
  Mémoire max : 512 Mo
  CPU max : 1 cœur''')

doc.add_heading('3.2.1.1 Langage de programmation des modèles — Python fortement recommandé', level=4)

doc.add_paragraph(
    'Une question importante concerne le langage de programmation dans lequel les modèles '
    'doivent être développés. Techniquement, le protocole sandbox repose uniquement sur des '
    'échanges fichiers via Docker (input.txt → conteneur → output/), ce qui rend la plateforme '
    'compatible avec n\'importe quel langage conteneurisable.'
)

doc.add_paragraph(
    'Cependant, en pratique, Python est le langage standard et recommandé pour tous les modèles '
    'publiés sur la plateforme, pour plusieurs raisons concrètes :'
)
add_bullet(doc, 'Guide officiel de publication : Le fichier how-to-publish-a-model.md (documentation développeur) utilise exclusivement FROM python:3.11-slim dans son Dockerfile d\'exemple.')
add_bullet(doc, 'Script d\'inférence : Le guide prescrit un script run.py (exécuté via CMD ["python", "/app/run.py"]) qui lit /sandbox/input.txt, traite l\'entrée, et écrit dans /sandbox/output/.')
add_bullet(doc, 'Assistant IA intégré : Sur la page d\'upload du portail développeur, un générateur de code automatique ("AI Prompt Generator") produit un squelette run.py avec la lecture de params.json et l\'écriture des résultats dans /sandbox/output/.')
add_bullet(doc, 'Écosystème IA/ML : L\'écrasante majorité des frameworks d\'IA (Transformers, PyTorch, TensorFlow, ONNX, Diffusers, LangChain) sont Python-first. Les développeurs cibles utilisent quasi-exclusivement Python.')
add_bullet(doc, 'Sandbox côté backend : Bien que le backend lui-même ne vérifie pas le langage du conteneur, toute la logique de test automatisé (docker_tester.py) et d\'extraction des sorties (sandbox_runner.py) est écrite en Python.')

doc.add_paragraph(
    'Exemple concret du Dockerfile prescrit par le guide officiel de publication :'
)

add_code_block(doc, '''# Dockerfile modèle — Guide officiel how-to-publish-a-model.md
FROM python:3.11-slim

LABEL maintainer="your-name" \\
      description="Example AI Model"

# Installation des dépendances Python
RUN pip install --no-cache-dir \\
    transformers==4.40.0 \\
    torch==2.2.2

# Téléchargement du modèle pendant le build
RUN python -c "\\
from transformers import pipeline; \\
pipeline('sentiment-analysis', model='cardiffnlp/...', cache_dir='/app/model')"

COPY run.py /app/run.py

WORKDIR /app

RUN mkdir -p /sandbox/input /sandbox/output

CMD ["python", "/app/run.py"]  ← Point d'entrée : script Python''')

doc.add_paragraph(
    'En résumé, la plateforme n\'impose pas Python au niveau du moteur Docker (un binaire Go, '
    'un script Node.js ou un programme R compilé fonctionnerait techniquement), mais toute '
    'la documentation officielle, les exemples, les assistants intégrés et l\'écosystème cible '
    'convergent vers Python comme unique langage pratique pour le développement de modèles sur '
    'AI Marketplace. Le Dockerfile du backend lui-même (FROM python:3.12-slim) confirme '
    'l\'orientation Python de l\'ensemble de la stack.'
)

doc.add_paragraph(
    'Pour que le backend puisse exécuter des conteneurs Docker, le socket Docker de l\'hôte '
    'est monté dans le conteneur backend via le volume suivant dans docker-compose.yml :'
)

add_code_block(doc, '''volumes:
  - /var/run/docker.sock:/var/run/docker.sock''')

doc.add_heading('3.2.2 Docker Tester — Validation des Uploads Développeurs', level=3)

doc.add_paragraph(
    'Le service docker_tester.py est responsable de la validation automatique des Dockerfiles '
    'soumis par les développeurs. Le processus fonctionne ainsi :'
)

doc.add_paragraph('1. Le développeur soumet un modèle avec un Dockerfile via l\'API POST /developer/models')
doc.add_paragraph('2. Le fichier Dockerfile est sauvegardé dans un dossier temporaire unique (/app/docker_tests/<uuid>/)')
doc.add_paragraph('3. Le backend exécute docker build pour construire l\'image à partir du Dockerfile')
doc.add_paragraph('4. Un conteneur de test est lancé avec l\'image construite (timeout 60 secondes)')
doc.add_paragraph('5. Le code de sortie du conteneur détermine la réussite ou l\'échec du test')
doc.add_paragraph('6. Les logs de build et d\'exécution sont capturés et stockés dans upload_history')

doc.add_paragraph(
    'Ce mécanisme garantit que seuls les modèles fonctionnels sont publiés sur la plateforme, '
    'maintenant ainsi la qualité du catalogue.'
)

doc.add_heading('3.3 Semaine 8 — Intégration du Système de Paiement Stripe', level=2)

doc.add_paragraph(
    'L\'intégration de Stripe a permis de mettre en place deux modes de monétisation : '
    'l\'achat définitif (buy) et la location temporaire (rent). Le flux de paiement est le suivant :'
)

add_bullet(doc, '1. L\'utilisateur clique sur "Acheter" ou "Louer" sur la page d\'un modèle')
add_bullet(doc, '2. Le frontend appelle POST /payments/purchase avec l\'ID du modèle et le type de licence')
add_bullet(doc, '3. Le backend crée une session Stripe Checkout avec les paramètres appropriés')
add_bullet(doc, '4. L\'utilisateur est redirigé vers la page de paiement Stripe')
add_bullet(doc, '5. Après paiement réussi, Stripe redirige vers /purchase-success')
add_bullet(doc, '6. Le backend vérifie la transaction et génère une clé de licence unique')
add_bullet(doc, '7. L\'utilisateur peut télécharger le modèle depuis sa bibliothèque')

doc.add_paragraph(
    'Le traitement des webhooks Stripe assure la synchronisation des statuts de paiement même '
    'en cas d\'interruption de la session utilisateur.'
)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
# CHAPITRE 4 : MOIS 3 — FONCTIONNALITÉS AVANCÉES & DÉPLOIEMENT
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('Chapitre 4 : Mois 3 — Fonctionnalités Avancées et Déploiement', level=1)

doc.add_paragraph(
    'Le troisième mois a été consacré aux fonctionnalités avancées (console administrateur, '
    'système de notifications, signalements), à la configuration du reverse proxy Nginx, '
    'et à la mise en place du pipeline CI/CD avec GitHub Actions.'
)

doc.add_heading('4.1 Semaines 9-10 — Console d\'Administration', level=2)

doc.add_paragraph(
    'La console administrateur (accessible via /admin) offre une interface complète pour '
    'la gestion de la plateforme. Les fonctionnalités développées sont :'
)

add_bullet(doc, 'Tableau de bord statistique — Nombre total d\'utilisateurs, modèles, revenus (graphiques Recharts)')
add_bullet(doc, 'Approbation/Rejet de modèles — Validation manuelle des modèles soumis avec revue des résultats de test Docker')
add_bullet(doc, 'Gestion des utilisateurs — Liste, filtrage par rôle, désactivation de comptes')
add_bullet(doc, 'Revue des signalements — Traitement des signalements (spam, contenu inapproprié, malware, etc.)')
add_bullet(doc, 'Historique des transactions — Vue complète de tous les achats et locations')

doc.add_heading('4.2 Semaine 11 — Configuration Nginx et Reverse Proxy', level=2)

doc.add_heading('4.2.1 Emplacement des fichiers de configuration Nginx', level=3)

doc.add_paragraph(
    'Les fichiers de configuration Nginx se trouvent dans le dossier nginx/ à la racine du projet :'
)

add_code_block(doc, '''nginx/
├── nginx.conf          ← Configuration principale Nginx
└── conf.d/
    └── default.conf    ← Configuration des sites / routes''')

doc.add_heading('4.2.2 Configuration principale (nginx.conf)', level=3)

doc.add_paragraph(
    'Le fichier nginx.conf définit les paramètres globaux du serveur :'
)

add_code_block(doc, '''events {
    worker_connections 1024;
    use epoll;
    multi_accept on;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;

    # Compression GZip
    gzip on;
    gzip_types text/plain text/css application/json
               application/javascript text/xml;
    gzip_comp_level 6;

    # Support des fichiers volumineux (uploads Docker)
    client_max_body_size 20G;
    proxy_read_timeout 3600s;
    proxy_send_timeout 3600s;

    include /etc/nginx/conf.d/*.conf;
}''')

doc.add_heading('4.2.3 Configuration des routes (default.conf)', level=3)

doc.add_paragraph(
    'Le fichier default.conf configure les trois routes principales du reverse proxy :'
)

add_code_block(doc, '''# Route /api/* → Backend FastAPI
location /api/ {
    proxy_pass http://backend/;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection 'upgrade';
    proxy_set_header Host $host;
    # Streaming pour gros uploads
    proxy_request_buffering off;
    proxy_buffering off;
    proxy_read_timeout 7200s;
}

# Route /docs → Documentation Swagger
location /docs {
    proxy_pass http://backend/docs;
}

# Route / → Frontend Next.js
location / {
    proxy_pass http://frontend;
}''')

doc.add_paragraph(
    'Le resolver Docker intégré (127.0.0.11) est utilisé pour éviter les erreurs 502 lors '
    'du redémarrage des conteneurs, en résolvant dynamiquement les noms d\'hôtes internes.'
)

doc.add_heading('4.3 Semaine 12 — Pipeline CI/CD avec GitHub Actions', level=2)

doc.add_paragraph(
    'Le pipeline CI/CD est défini dans le fichier .github/workflows/ci.yml. Il s\'exécute à chaque '
    'push sur la branche main et à chaque pull request. Le pipeline comprend les étapes suivantes :'
)

add_bullet(doc, 'Lint & Type Check — Ruff pour le code Python, TypeScript check pour le frontend')
add_bullet(doc, 'Backend Tests — Lancement de PostgreSQL + Redis en service containers, exécution de pytest (7 fichiers de test, plus de 50 cas de test)')
add_bullet(doc, 'Frontend Build — npm run build pour la compilation Next.js de production')
add_bullet(doc, 'Docker Build & Push — Construction des images backend et frontend, push vers GitHub Container Registry (ghcr.io) — uniquement sur push vers main')
add_bullet(doc, 'Deploy (placeholder) — Étape de déploiement SSH préparée pour le futur')

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
# CHAPITRE 5 : GUIDE TECHNIQUE DÉTAILLÉ
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('Chapitre 5 : Guide Technique — Installation et Exécution Pas à Pas', level=1)

doc.add_paragraph(
    'Ce chapitre présente un guide complet et reproductible pour installer, configurer et '
    'exécuter le projet AI Marketplace depuis zéro. Chaque étape est décrite avec les commandes '
    'exactes à exécuter et les emplacements précis des fichiers.'
)

doc.add_heading('5.1 Prérequis', level=2)
add_bullet(doc, 'Docker Desktop installé et en cours d\'exécution')
add_bullet(doc, 'Git installé pour le clonage du dépôt')
add_bullet(doc, 'Port 80 disponible sur la machine hôte (ou modifier le port dans docker-compose.yml)')

doc.add_heading('5.2 Étape 1 — Clonage du projet', level=2)
add_code_block(doc, 'git clone <url-du-repo>')
add_code_block(doc, 'cd project')

doc.add_heading('5.3 Étape 2 — Vérification du fichier .env', level=2)

doc.add_paragraph(
    'Le fichier .env doit se trouver à la racine du projet (C:\\...\\project\\.env). '
    'Vérifier qu\'il contient bien toutes les variables requises. En environnement de développement, '
    'les valeurs par défaut fournies dans le dépôt sont suffisantes. Ne pas exposer ce fichier '
    'en production (il est déjà dans .gitignore).'
)

add_code_block(doc, '''# Vérifier le contenu du .env
cat .env   # Sur Linux/Mac
type .env  # Sur Windows''')

doc.add_heading('5.4 Étape 3 — Placement des Dockerfiles', level=2)

doc.add_paragraph(
    'Les Dockerfiles doivent être positionnés exactement comme suit pour que docker-compose.yml '
    'les trouve :'
)

add_code_block(doc, '''project/
├── docker-compose.yml        ← Référence le contexte ./backend et ./frontend
├── backend/
│   └── Dockerfile            ← Dockerfile du backend (Python 3.12-slim)
└── frontend/
    └── Dockerfile            ← Dockerfile du frontend (Node 20-alpine multi-stage)''')

doc.add_paragraph(
    'Le docker-compose.yml référence ces fichiers via les directives build:'
)

add_code_block(doc, '''services:
  backend:
    build:
      context: ./backend      # Dossier contenant le Dockerfile
      dockerfile: Dockerfile  # Nom du fichier Dockerfile

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile''')

doc.add_paragraph(
    'Si les Dockerfiles ne sont pas à ces emplacements, Docker Compose générera une erreur '
    '"Cannot locate specified Dockerfile".'
)

doc.add_heading('5.5 Étape 4 — Construction et lancement initial', level=2)

doc.add_paragraph(
    'Depuis la racine du projet, exécuter la commande de build et lancement :'
)

add_code_block(doc, '# Construction et lancement de tous les services')
add_code_block(doc, 'docker compose up --build')

doc.add_paragraph(
    'Le processus de build initial peut prendre 5 à 10 minutes selon la connexion internet '
    '(téléchargement des images de base et des dépendances). Les logs s\'affichent dans le terminal. '
    'Une fois tous les services démarrés, les URLs suivantes sont accessibles :'
)

add_code_block(doc, '''Frontend     → http://localhost
API Docs     → http://localhost/docs
Redoc        → http://localhost/redoc''')

doc.add_heading('5.6 Étape 5 — Lancement en mode détaché (recommandé)', level=2)

doc.add_paragraph(
    'Pour lancer les services en arrière-plan, utiliser l\'option -d :'
)

add_code_block(doc, 'docker compose up -d --build')

doc.add_paragraph(
    'Pour vérifier que tous les conteneurs sont en cours d\'exécution :'
)

add_code_block(doc, 'docker compose ps')

doc.add_paragraph('Sortie attendue :')

add_code_block(doc, '''NAME                       STATUS
ai_marketplace_db          Up (healthy)
ai_marketplace_redis       Up (healthy)
ai_marketplace_backend     Up (healthy)
ai_marketplace_frontend    Up
ai_marketplace_nginx       Up''')

doc.add_heading('5.7 Étape 6 — Vérification des logs', level=2)

doc.add_paragraph(
    'En cas de problème, consulter les logs d\'un service spécifique :'
)

add_code_block(doc, '# Logs du backend (suivi en temps réel)')
add_code_block(doc, 'docker compose logs -f backend')
add_code_block(doc, '')
add_code_block(doc, '# Logs du frontend')
add_code_block(doc, 'docker compose logs -f frontend')
add_code_block(doc, '')
add_code_block(doc, '# Logs de tous les services')
add_code_block(doc, 'docker compose logs -f')

doc.add_heading('5.8 Étape 7 — Arrêt des services', level=2)

add_code_block(doc, '# Arrêter tous les services (conserve les volumes)')
add_code_block(doc, 'docker compose down')
add_code_block(doc, '')
add_code_block(doc, '# Arrêter et supprimer les volumes (réinitialisation complète)')
add_code_block(doc, 'docker compose down -v')

doc.add_heading('5.9 Commandes de maintenance courantes', level=2)

add_code_block(doc, '# Redémarrer un service après modification du code')
add_code_block(doc, 'docker compose restart backend')
add_code_block(doc, '')
add_code_block(doc, '# Reconstruire un seul service')
add_code_block(doc, 'docker compose up -d --build backend')
add_code_block(doc, '')
add_code_block(doc, '# Accéder au shell du conteneur backend')
add_code_block(doc, 'docker compose exec backend bash')
add_code_block(doc, '')
add_code_block(doc, '# Ré-exécuter le seed de la base de données')
add_code_block(doc, 'docker compose exec backend python seed.py')
add_code_block(doc, '')
add_code_block(doc, '# Lister les images Docker du projet')
add_code_block(doc, 'docker images | grep marketplace')

doc.add_heading('5.10 Comptes de démonstration', level=2)

doc.add_paragraph(
    'Après le premier lancement, le seed automatique crée trois comptes de test :'
)

doc.add_paragraph()
table = doc.add_table(rows=4, cols=3, style='Light Grid Accent 1')
hdr = table.rows[0].cells
hdr[0].text = 'Rôle'
hdr[1].text = 'Email'
hdr[2].text = 'Mot de passe'
data = [
    ['Administrateur', 'admin@demo.com', 'Admin@2026'],
    ['Développeur', 'dev@demo.com', 'Dev@2026'],
    ['Utilisateur', 'user@demo.com', 'User@2026'],
]
for i, row_data in enumerate(data):
    row = table.rows[i + 1].cells
    row[0].text = row_data[0]
    row[1].text = row_data[1]
    row[2].text = row_data[2]

doc.add_heading('5.11 Backend Dockerfile — Détails techniques', level=2)

doc.add_paragraph(
    'Le Dockerfile du backend (backend/Dockerfile) contient une configuration spécifique '
    'pour permettre le Docker-in-Docker (DinD) nécessaire au sandbox :'
)

add_code_block(doc, '''FROM python:3.12-slim

# Installation des dépendances système + Docker CLI + BuildX
RUN apt-get update && apt-get install -y --no-install-recommends \\
    gcc libpq-dev curl gnupg lsb-release && \\
    curl -fsSL https://download.docker.com/linux/debian/gpg | \\
      gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg && \\
    echo "deb [arch=amd64 signed-by=...] https://..." \\
      > /etc/apt/sources.list.d/docker.list && \\
    apt-get update && apt-get install -y --no-install-recommends \\
      docker-ce-cli docker-buildx-plugin && \\
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Installation des dépendances Python (cache de couche)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Création des dossiers de travail
RUN mkdir -p /app/uploads /app/docker_tests /app/sandbox_runs

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000",
     "--timeout-keep-alive", "7200", "--loop", "asyncio"]''')

doc.add_paragraph(
    'Points importants à noter :'
)
add_bullet(doc, 'Le client Docker (docker-ce-cli) et le plugin BuildX sont installés dans le conteneur pour permettre les opérations de build Docker.')
add_bullet(doc, 'Les dossiers /app/uploads, /app/docker_tests et /app/sandbox_runs sont créés pour stocker respectivement les fichiers uploadés, les tests Docker, et les exécutions du sandbox.')
add_bullet(doc, 'Le timeout keep-alive est réglé à 7200 secondes (2 heures) pour supporter les uploads volumineux et les opérations Docker longues.')
add_bullet(doc, 'La boucle asyncio est explicitement spécifiée (--loop asyncio) car uvicorn peut détecter incorrectement la boucle sur certains systèmes.')

doc.add_heading('5.12 Résolution des problèmes courants', level=2)

doc.add_paragraph('Problème : "Cannot locate specified Dockerfile"')
doc.add_paragraph(
    'Solution : Vérifier que les Dockerfiles sont bien placés dans backend/ et frontend/ '
    'respectivement. Le docker-compose.yml référence ces chemins via la directive context:.'
)

doc.add_paragraph('Problème : "Connection refused" sur le backend')
doc.add_paragraph(
    'Solution : Vérifier que les conteneurs PostgreSQL et Redis sont healthy avant que le '
    'backend ne démarre. Le docker-compose.yml utilise depends_on avec condition: service_healthy '
    'pour garantir l\'ordre de démarrage.'
)

doc.add_paragraph('Problème : Erreur 502 Bad Gateway via Nginx')
doc.add_paragraph(
    'Solution : Vérifier que les conteneurs backend et frontend sont en cours d\'exécution. '
    'Le resolver Docker 127.0.0.11 configuré dans Nginx résout dynamiquement les noms d\'hôtes. '
    'Redémarrer Nginx après un redémarrage des conteneurs : docker compose restart nginx.'
)

doc.add_paragraph('Problème : Les images Docker ne se reconstruisent pas')
doc.add_paragraph(
    'Solution : Utiliser l\'option --build pour forcer la reconstruction : '
    'docker compose up -d --build. Sans cette option, Docker Compose utilise les images en cache.'
)

doc.add_page_break()

# ═══════════════════════════════════════════════════════════════════════
# CONCLUSION
# ═══════════════════════════════════════════════════════════════════════
doc.add_heading('Conclusion', level=1)

doc.add_paragraph(
    'Ce stage de trois mois a été une expérience extrêmement enrichissante qui m\'a permis '
    'de concevoir et développer une application full-stack complète en conditions réelles. '
    'Le projet AI Marketplace m\'a confronté à des problématiques techniques variées allant '
    'de l\'architecture micro-services à la conteneurisation avancée avec Docker-in-Docker.'
)

doc.add_heading('Compétences acquises', level=2)
add_bullet(doc, 'Maîtrise de l\'écosystème Docker : Dockerfiles multi-stage, Docker Compose, Docker-in-Docker, gestion des volumes et des réseaux.')
add_bullet(doc, 'Développement d\'API REST asynchrones avec FastAPI et SQLAlchemy 2.0 en mode asynchrone.')
add_bullet(doc, 'Développement frontend moderne avec Next.js 14 App Router, TypeScript strict et Tailwind CSS.')
add_bullet(doc, 'Intégration de services externes : Stripe pour les paiements, SMTP pour les emails.')
add_bullet(doc, 'Mise en place d\'un reverse proxy Nginx avec configuration avancée (streaming, timeouts, resolver Docker).')
add_bullet(doc, 'Automatisation CI/CD avec GitHub Actions : lint, tests automatisés, build et publication d\'images Docker.')
add_bullet(doc, 'Sécurité : authentification JWT avec rotation de tokens, rate limiting, CORS, validation des entrées utilisateur.')
add_bullet(doc, 'Gestion de projet agile avec itérations hebdomadaires et revues régulières.')

doc.add_heading('Perspectives d\'évolution', level=2)

doc.add_paragraph(
    'Plusieurs axes d\'amélioration ont été identifiés pour les versions futures de la plateforme :'
)
add_bullet(doc, 'Déploiement sur un cluster Kubernetes (K8s) pour une scalabilité horizontale.')
add_bullet(doc, 'Ajout d\'un système de marketplace décentralisée avec blockchain pour la gestion des licences.')
add_bullet(doc, 'Implémentation d\'un système de recommandation basé sur l\'IA pour suggérer des modèles pertinents.')
add_bullet(doc, 'Support multi-langues (internationalisation i18n).')
add_bullet(doc, 'Intégration de passerelles de paiement supplémentaires (PayPal, crypto-monnaies).')
add_bullet(doc, 'Monitoring avancé avec Prometheus et Grafana.')

doc.add_paragraph(
    'En conclusion, ce stage a constitué une étape déterminante dans mon parcours de formation. '
    'Il m\'a permis de consolider mes connaissances théoriques par une application pratique sur '
    'un projet d\'envergure, tout en développant mon autonomie et ma capacité à résoudre des '
    'problèmes techniques complexes. Je suis convaincu que les compétences acquises durant ces '
    'trois mois constitueront un atout majeur pour ma future carrière professionnelle.'
)

# ═══════════════════════════════════════════════════════════════════════
# SAUVEGARDE
# ═══════════════════════════════════════════════════════════════════════
output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Rapport_Stage_AI_Marketplace_v2.docx')
doc.save(output_path)
print(f'Rapport généré avec succès : {output_path}')
