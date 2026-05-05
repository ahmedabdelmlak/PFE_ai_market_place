# AI Marketplace — PFE Book
## Projet de Fin d'Études — Plateforme de Marketplace pour Modèles d'Intelligence Artificielle

**Auteur :** Ahmed Abdelmalak  
**Encadrant :** _______________  
**Année universitaire :** 2025-2026  
**Établissement :** Faculté des Sciences de Tunis / ISET / ESPRIT  

---

# Architecture & Infrastructure

## 1. Architecture Globale du Système

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Navigateur Web"]
        DevCLI["Docker CLI (dev)"]
    end

    subgraph "Reverse Proxy"
        Nginx["Nginx :80\nReverse Proxy + Static"]
    end

    subgraph "Application Layer"
        Next["Next.js 14\nFrontend App\nPort 3000"]
        FastAPI["FastAPI\nBackend API\nPort 8000"]
    end

    subgraph "Data Layer"
        PG[("PostgreSQL 16\nDonnées métier")]
        Redis[("Redis 7\nCache + Rate Limiting")]
    end

    subgraph "External Services"
        Stripe["Stripe API\nPaiements test"]
        Gmail["Gmail SMTP\nEmails (verif, reset)"]
    end

    subgraph "Docker Infrastructure"
        DockerD["Docker Daemon\n/var/run/docker.sock\nSandbox + Tests"]
    end

    Browser --> Nginx
    DevCLI --> DockerD

    Nginx -->|"/api/*"| FastAPI
    Nginx -->|"/*"| Next

    Next -->|HTTP REST| FastAPI
    FastAPI --> PG
    FastAPI --> Redis
    FastAPI --> Stripe
    FastAPI --> Gmail
    FastAPI -->|"docker exec"| DockerD
```

## 2. Architecture Microservices Conteneurisée

```mermaid
graph LR
    subgraph "docker-compose.yml"
        DB[(postgres:16\nPort 5432)]
        Cache[(redis:7\nPort 6379)]
        BE[backend:FastAPI\nPort 8000]
        FE[frontend:Next.js\nPort 3000]
        RP[nginx:1.25\nPort 80]
    end

    RP -->|proxy_pass| FE
    RP -->|proxy_pass /api/| BE
    BE --> DB
    BE --> Cache
    BE -->|"/var/run/docker.sock"| HostDocker[Docker Host]
    FE -.->|"build args\nNEXT_PUBLIC_*"| FE
```

## 3. Schéma de la Base de Données

```mermaid
erDiagram
    users ||--o{ ai_models : "developer_id (FK)"
    users ||--o{ purchases : "user_id (FK)"
    users ||--o{ reviews : "user_id (FK)"
    users ||--o{ notifications : "user_id (FK)"
    users ||--o{ wishlists : "user_id (FK)"
    users ||--o{ sandbox_usage : "user_id (FK)"
    users ||--o{ upload_history : "developer_id (FK)"

    ai_models ||--o{ purchases : "model_id (FK)"
    ai_models ||--o{ reviews : "model_id (FK)"
    ai_models ||--o{ wishlists : "model_id (FK)"
    ai_models ||--o{ sandbox_usage : "model_id (FK)"

    users {
        uuid id PK
        string email UK
        string username UK
        string full_name
        string hashed_password
        enum role "user|developer|admin"
        boolean is_active
        boolean is_verified
        string verification_token
        string reset_token
        string refresh_token
        datetime refresh_token_expires
        boolean two_fa_enabled
        datetime created_at
        datetime updated_at
    }

    ai_models {
        uuid id PK
        string name
        string slug UK
        string short_description
        text description
        enum category "nlp|vision|audio|multimodal|code|data|other"
        json tags
        enum status "pending|approved|rejected|draft"
        float price
        float sale_price
        datetime sale_end
        json rental_options
        boolean is_featured
        string docker_image_tag
        string version
        string license_type
        int free_trial_limit
        int total_downloads
        float total_revenue
        float average_rating
        int rating_count
        json tech_stack
        json input_types
        json output_types
        json model_params
        uuid developer_id FK
        datetime created_at
        datetime updated_at
    }

    purchases {
        uuid id PK
        float amount
        string currency
        enum status "pending|completed|failed|refunded|expired"
        enum purchase_type "buy|rent"
        string license_key UK
        datetime rental_expires_at
        string transaction_id
        uuid user_id FK
        uuid model_id FK
        datetime created_at
    }

    reviews {
        uuid id PK
        int rating "1-5"
        text comment
        boolean is_anonymous
        uuid user_id FK
        uuid model_id FK
        datetime created_at
    }

    wishlists {
        uuid id PK
        uuid user_id FK
        uuid model_id FK
        datetime created_at
    }

    sandbox_usage {
        uuid id PK
        uuid user_id FK
        uuid model_id FK
        int usage_count
        datetime last_used
    }

    notifications {
        uuid id PK
        string title
        text message
        enum type "upload_testing|upload_passed|upload_failed|model_approved|model_rejected|sale_alert|info"
        boolean is_read
        uuid user_id FK
        datetime created_at
    }

    upload_history {
        uuid id PK
        enum status "testing|test_passed|test_failed|approved|rejected"
        uuid developer_id FK
        string model_name
        uuid model_id FK
        text build_log
        text run_log
        json error_list
        datetime created_at
        datetime resolved_at
    }
```

## 4. Diagramme de Cas d'Utilisation

```mermaid
graph TB
    subgraph "Acteurs"
        V[Visiteur]
        U[Utilisateur]
        D[Développeur]
        A[Administrateur]
        STRIPE[Stripe API]
        DOCKER[Docker Daemon]
    end

    subgraph "Cas d'utilisation marché"
        V -->|s'inscrire| REG[Register]
        V -->|parcourir| BROWSE[Browse Models]
        U -->|tester| SANDBOX[Live Sandbox]
        U -->|acheter| BUY[Buy Model]
        U -->|louer| RENT[Rent Model]
        U -->|évaluer| REVIEW[Review 5★]
        U -->|wishlist| WISH[Add to Wishlist]
        U -->|panier| CART[Cart Checkout]
    end

    subgraph "Cas d'utilisation développeur"
        D -->|uploader| UPLOAD[Upload Docker .tar]
        D -->|éditer| EDIT[Edit Model + Sale]
        D -->|config louer| RENTCFG[Set Rental Options]
        D -->|suivre| HIST[Upload History]
    end

    subgraph "Cas d'utilisation admin"
        A -->|approuver| APPROVE[Approve/Reject]
        A -->|analytics| ANALYTICS[Deep Analytics]
        A -->|gérer| MANAGE[Manage Users/Models/Reviews]
    end

    BUY --> STRIPE
    RENT --> STRIPE
    SANDBOX --> DOCKER
    UPLOAD --> DOCKER
```

## 5. Diagramme de Séquence — Achat via Stripe

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant FE as Next.js
    participant BE as FastAPI
    participant DB as PostgreSQL
    participant ST as Stripe API

    U->>FE: Clic "Buy for $29.99"
    FE->>BE: POST /payments/create-checkout-session
    BE->>DB: Vérifie modèle approuvé
    BE->>DB: Vérifie pas déjà acheté
    BE->>ST: stripe.checkout.Session.create()
    ST-->>BE: { url: "https://checkout.stripe.com/..." }
    BE-->>FE: { url }
    FE->>U: window.location = url
    U->>ST: Page de paiement Stripe
    Note over U,ST: Carte test: 4242 4242 4242 4242
    ST->>U: Redirection success_url
    U->>FE: /purchase-success?session_id=cs_xxx
    FE->>BE: POST /payments/verify-checkout
    BE->>ST: Session.retrieve(cs_xxx)
    ST-->>BE: { payment_status: "paid" }
    BE->>DB: INSERT purchase (status=completed)
    BE->>DB: UPDATE model (total_downloads++, total_revenue++)
    BE-->>FE: { purchased: 1, models: ["GPT Summarizer"] }
    FE->>U: "Ajouté à votre bibliothèque!"
```

## 6. Diagramme de Séquence — Sandbox Docker

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant FE as Next.js
    participant BE as FastAPI
    participant DB as PostgreSQL
    participant DK as Docker Daemon

    U->>FE: Entre prompt + clic "Run Model"
    FE->>BE: POST /models/{id}/sandbox
    BE->>DB: Vérifie modèle + docker_image_tag
    BE->>DB: Vérifie achat ou limite 3/jour
    alt Acheté
        BE->>BE: Accès illimité
    else Non acheté
        BE->>DB: SELECT sandbox_usage
        alt usage >= 3 aujourd'hui
            BE-->>FE: 429 "Limite quotidienne atteinte"
        else OK
            BE->>DB: Incrémente usage_count
        end
    end
    BE->>DK: docker create --memory=512m --network=none
    BE->>DK: docker cp input.txt → container:/sandbox/
    BE->>DK: docker start -a
    DK-->>BE: Container stdout + exit code
    BE->>DK: docker cp container:/sandbox/output/ → host
    BE->>BE: Parse output (txt/png/mp3/csv/xlsx/pdf)
    BE-->>FE: { output_type, content (base64), latency_ms }
    FE->>U: Affiche résultat (texte/image/audio/download)
```

## 7. Diagramme de Séquence — Location (Rent)

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant FE as Next.js
    participant BE as FastAPI
    participant DB as PostgreSQL
    participant ST as Stripe

    U->>FE: Sélectionne "Rent weekly - $9.99"
    FE->>BE: POST /payments/create-checkout-session
    Note over BE: { model_id, rental_period: "week" }
    BE->>DB: Vérifie rental_options du modèle
    BE->>DB: Vérifie pas déjà actif (buy ou rent valide)
    BE->>ST: Session.create(amount=9.99, metadata.rental_period="week")
    ST-->>BE: { url }
    BE-->>FE: { url }
    FE->>ST: Redirection Stripe
    U->>ST: Paiement
    ST->>FE: /purchase-success?session_id=cs_xxx
    FE->>BE: POST /payments/verify-checkout
    BE->>ST: Session.retrieve()
    BE->>DB: INSERT purchase (purchase_type=rent, rental_expires_at=now+7j)
    BE-->>FE: { purchased: 1, rental: true, rental_period: "week" }
    FE->>U: "Location confirmée! Expire le XX/XX"
```

## 8. Diagramme de Flux — Pipeline de Validation Docker

```mermaid
flowchart TD
    A[Développeur upload .tar] --> B{docker load}
    B -->|Échec| C[Notification: load failed]
    B -->|Succès| D[Obtenir image_tag]
    D --> E{docker create + docker cp input}
    E -->|Échec| F[Notification: test failed + logs]
    E -->|Succès| G{docker start -a}
    G --> H{Container exit code?}
    H -->|0 + output files| I[TEST PASSED]
    H -->|Non-zero| J{Output files exist?}
    J -->|Oui| I
    J -->|Non| F
    I --> K[Modèle → status=pending]
    K --> L[Admin review]
    L -->|Approuve| M[status=approved → Marketplace]
    L -->|Rejette| N[status=rejected + raison]
```

## 9. Diagramme d'Infrastructure Réseau

```mermaid
graph TB
    subgraph "Host Machine"
        subgraph "Réseau Docker: internal (bridge)"
            Nginx[Nginx :80]
            Frontend[Next.js :3000]
            Backend[FastAPI :8000]
            DB[(PostgreSQL :5432)]
            Cache[(Redis :6379)]
        end
        DockerSock["/var/run/docker.sock"]
    end

    Internet((Internet)) -->|":80"| Nginx
    Nginx -->|"/api/*"| Backend
    Nginx -->|"/*"| Frontend
    Frontend -->|"HTTP /api/*"| Nginx
    Backend -->|"TCP :5432"| DB
    Backend -->|"TCP :6379"| Cache
    Backend -->|"Mount"| DockerSock

    subgraph "Sandbox Containers (éphémères)"
        SC1[Container 1\n--memory=512m\n--network=none]
        SC2[Container 2\n--memory=512m\n--network=none]
    end
    Backend -->|"docker create/start/cp"| SC1
    Backend -->|"docker create/start/cp"| SC2
```

## 10. Diagramme de Composants Frontend

```mermaid
graph TB
    subgraph "Next.js App Router"
        Layout[Layout.tsx\nShell + Toaster]
        Navbar[Navbar.tsx\nCart badge, notif bell]
        Home[HomePage\nFeatured + Trending]
        Marketplace[MarketplacePage\nSearch + Filter]
        ModelDetail["[slug]/page.tsx\nSandbox + Reviews"]
        Sandbox[/sandbox\nFull sandbox]
        Library[/library\nMy Library]
        Cart[/cart\nMulti-item checkout]
        AdminDashboard[Admin Dashboard\nDeep Analytics]
        Developer[Developer Portal\nUpload + Edit]
        Auth[Auth Pages\nRegister / Login / Reset]
        Wishlist[Wishlist Page]
        Docs[/docs\nDocumentation]
    end

    subgraph "Zustand Stores"
        AuthStore[useAuthStore\nUser + Token + Refresh]
        CartStore[useCartStore\nItems + localStorage]
    end

    Navbar --> AuthStore
    Navbar --> CartStore
    ModelDetail --> CartStore
    Cart --> CartStore
    Layout --> Navbar
```

## 11. Modèle Logique des Données (Résumé)

| Table | Lignes | Relations |
|-------|--------|-----------|
| `users` | ~150 | → models, purchases, reviews, notifications, wishlist, sandbox_usage, upload_history |
| `ai_models` | ~50 | developer ∈ users; → purchases, reviews, wishlist, sandbox_usage |
| `purchases` | ~200 | user ∈ users, model ∈ ai_models |
| `reviews` | ~80 | user ∈ users, model ∈ ai_models |
| `wishlists` | ~60 | user ∈ users, model ∈ ai_models |
| `sandbox_usage` | ~300 | user ∈ users, model ∈ ai_models |
| `notifications` | ~400 | user ∈ users |
| `upload_history` | ~25 | developer ∈ users, model ∈ ai_models |

## 12. Flux d'Authentification avec Refresh Token

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant FE as Next.js
    participant BE as FastAPI
    participant DB as PostgreSQL

    U->>FE: Login (email + password)
    FE->>BE: POST /auth/login
    BE->>DB: Vérifie credentials
    BE->>BE: Generates access_token (60min JWT)
    BE->>BE: Generates refresh_token (7j, stored DB)
    BE->>DB: Store refresh_token + expiry
    BE-->>FE: { access_token, refresh_token, user }
    FE->>FE: localStorage.setItem(...)

    Note over U,DB: --- Access token expire après 60 min ---

    FE->>BE: GET /models (Bearer expired_token)
    BE-->>FE: 401 Unauthorized
    FE->>BE: POST /auth/refresh { refresh_token }
    BE->>DB: Vérifie refresh_token + expiry
    BE->>BE: New access_token + new refresh_token
    BE->>DB: Update refresh_token (rotation)
    BE-->>FE: { new_access_token, new_refresh_token }
    FE->>BE: Retry original request
    BE-->>FE: 200 OK
```

## 13. Structure du Projet (Arborescence)

```
project/
├── .env                          (variables environnement: DB, JWT, Stripe, SMTP)
├── docker-compose.yml            (5 services orchestrés)
├── nginx/
│   ├── nginx.conf                (config globale)
│   └── conf.d/default.conf       (reverse proxy rules)
├── backend/                      🐍 FastAPI + SQLAlchemy
│   ├── Dockerfile
│   ├── requirements.txt          (fastapi, sqlalchemy, stripe, jose, etc.)
│   ├── main.py                   (entry point, lifespan, middleware)
│   ├── config.py                 (Pydantic Settings)
│   ├── database.py               (async engine, session, create_tables)
│   ├── security.py               (JWT, bcrypt, refresh tokens)
│   ├── seed.py                   (demo data)
│   ├── models/                   (8 ORM models)
│   │   ├── user.py, ai_model.py, payment.py, review.py
│   │   ├── wishlist.py, sandbox_usage.py, notification.py
│   │   └── upload_history.py
│   ├── schemas/                  (Pydantic v2 schemas)
│   │   ├── user.py, ai_model.py, payment.py
│   ├── routers/                  (10 route files)
│   │   ├── auth.py, models.py, payments.py, reviews.py
│   │   ├── developer.py, admin.py, users.py
│   │   ├── notifications.py, reports.py, wishlist.py
│   ├── services/
│   │   ├── sandbox_runner.py     (exécution Docker sandbox)
│   │   └── docker_tester.py      (validation auto des uploads)
│   └── tests/                    (pytest 61 tests)
│       ├── conftest.py
│       ├── test_auth.py, test_models.py, test_payments.py
│       ├── test_reviews.py, test_developer_admin.py
│       └── test_wishlist_users.py
├── frontend/                     ⚛️ Next.js 14 App Router
│   ├── Dockerfile
│   ├── package.json              (next, react, tailwind, zustand, etc.)
│   ├── tailwind.config.js
│   └── src/
│       ├── app/                  (Pages: App Router)
│       │   ├── layout.tsx, page.tsx
│       │   ├── marketplace/      ([slug], search, filter)
│       │   ├── sandbox/, library/, cart/, wishlist/
│       │   ├── auth/             (login, register, verify, reset)
│       │   ├── admin/            (dashboard, models, users, payments, etc.)
│       │   ├── developer/        (upload, edit, history)
│       │   ├── docs/             (documentation)
│       │   ├── dashboard/        (user dashboard)
│       │   ├── profile/          (edit profile + change password)
│       │   ├── pricing/, purchase-success/, notifications/
│       ├── components/           (Navbar, Footer, ModelCard, Toaster)
│       ├── lib/                  (api.ts with auto-refresh, utils.ts)
│       ├── store/                (authStore.ts, cartStore.ts)
│       └── types/                (TypeScript interfaces)
```

## 14. Statistiques du Projet

| Métrique | Valeur |
|----------|--------|
| **Lignes de code** | ~12,400+ (4,600 Python + 7,800 TypeScript/TSX) |
| **Modèles ORM** | 8 (users, ai_models, purchases, reviews, wishlists, sandbox_usage, notifications, upload_history) |
| **Endpoints API** | 55+ routes REST |
| **Pages frontend** | 22 pages (App Router) |
| **Tests automatisés** | 61 (pytest — 100% passing) |
| **Services Docker** | 5 (db, redis, backend, frontend, nginx) |
| **Colonnes DB** | 75+ |
| **Icônes Lucide** | 40+ icônes différentes |

## 15. Chapitres du Rapport

| Chapitre | Pages est. | Contenu |
|----------|-----------|---------|
| Introduction Générale | 5 | Contexte, problématique, objectifs, méthodologie |
| État de l'Art | 15 | IA/ML, Docker, DinD, plateformes existantes |
| Analyse et Conception | 25 | Besoins, UML, architecture, protocole sandbox, BD |
| Réalisation | 30 | Backend, frontend, desktop, Docker, Stripe, email |
| Validation | 12 | Stratégie test, 61 tests, résultats, limites |
| Conclusion | 3 | Synthèse, apports, perspectives |
| Annexes | 8 | Dockerfile, run.py, .env, docker-compose |
| **TOTAL** | **~98** | |

## 16. Vue Globale du Système (C4 - Level 1)

```mermaid
graph TB
    subgraph "External"
        USER[Utilisateur]
        DEV[Développeur]
        ADMIN[Administrateur]
        STRIPE[Stripe API]
        GMAIL[Gmail SMTP]
    end

    subgraph "AI Marketplace Platform"
        WEB["Application Web\nNext.js + FastAPI\nDocker Compose"]
        DATA[("Base de données\nPostgreSQL + Redis")]
    end

    subgraph "Sandbox Environment"
        DOCKER[Docker Daemon\nConteneurs éphémères]
    end

    USER -->|"HTTP"| WEB
    DEV -->|"HTTP + Upload .tar"| WEB
    ADMIN -->|"HTTP"| WEB
    WEB -->|"SQL"| DATA
    WEB -->|"REST"| STRIPE
    WEB -->|"SMTP"| GMAIL
    WEB -->|"docker.sock"| DOCKER
```
