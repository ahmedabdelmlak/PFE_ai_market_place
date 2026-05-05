# AI Marketplace - Projet PFE

## Sujet du projet
Conception et realisation d'une plateforme marketplace pour modeles d'intelligence artificielle. La solution permet de publier, decouvrir, tester et acheter des modeles IA, avec gestion des roles (user, developer, admin), paiement, bibliotheque utilisateur et validation des contenus.

## Cahier des charges du projet (contexte et definition du probleme)
### Contexte
- Le nombre de modeles IA augmente rapidement, mais leur decouverte et evaluation restent difficiles.
- Les utilisateurs veulent tester les modeles avant achat et gerer leurs acces.
- Les developpeurs ont besoin d'un canal de distribution fiable et monetisable.
- La plateforme doit rester simple a deployer et maintenir (Docker).

### Definition du probleme
Dans un contexte de liberalisation economique, l'acces a une information fiable et a des solutions technologiques devient essentiel pour la competitivite des entreprises. En Tunisie, l'APII (Agence de Promotion de l'Industrie et de l'Innovation), a travers sa mission definie par la Loi n 87-50 du 2 aout 1987, vise a mettre en place et gerer une Banque de Donnees Industrielles pour faciliter l'identification des projets et des opportunites.

Cependant, les systemes actuels montrent des limites : l'information reste fragmentee et l'acces aux solutions innovantes, notamment en intelligence artificielle, demeure difficile.

- Centraliser le catalogage des modeles IA avec recherche, filtre et fiche detaillee.
- Offrir un environnement de test isole (sandbox) et/ou un usage depuis la bibliotheque apres achat.
- Gerer les achats, locations, licences et droits d'acces.
- Mettre a disposition un espace developpeur pour publier et suivre les modeles.
- Fournir un back-office admin pour moderer et piloter la plateforme.
- Assurer securite, performance, scalabilite et tracabilite.

## Objectifs du projet
- Mettre en place un catalogue de modeles IA avec pages detaillees.
- Permettre l'authentification, la gestion des comptes et des roles.
- Implementer un parcours d'achat/location avec gestion des acces.
- Offrir une bibliotheque personnelle pour utiliser les modeles acquis.
- Proposer un portail developpeur (upload, statut, suivi).
- Fournir un espace admin (approbation, statistiques, moderation).
- Livrer une architecture dockerisee facile a deployer.

## Choix techniques (logiciel, materiel, plan de travail)
### Logiciel
- Frontend: Next.js 14, TypeScript, Tailwind CSS, Framer Motion, Zustand, Axios
- Backend: FastAPI, SQLAlchemy async, Pydantic v2, JWT
- Base de donnees: PostgreSQL 16
- Cache et rate limiting: Redis 7
- Reverse proxy: Nginx 1.25
- Conteneurisation: Docker + Docker Compose
- Paiements: Stripe (mode test)
- Emails: SMTP (verification et reset)

### Materiel (requis minimal)
- PC ou serveur x64 compatible Docker
- Docker Desktop (ou Docker Engine)
- Connexion Internet pour dependances et services externes
- Stockage suffisant pour images Docker et base de donnees

### Plan de travail (etapes)
1. Analyse des besoins et redaction du cahier des charges
2. Conception de l'architecture et du schema de donnees
3. Implementation du backend (API, securite, paiement, roles)
4. Implementation du frontend (UI, parcours utilisateur, bibliotheque)
5. Integration Docker, Nginx et variables d'environnement
6. Tests fonctionnels et ajustements
7. Documentation et livraison finale

## Journal de stage (14 semaines, du 01-02-26 au 01-05-26)
- Semaine 1 (01-02-26 au 06-02-26): Prise en main du sujet, revue du cahier des charges, planification.
- Semaine 2 (07-02-26 au 12-02-26): Etude de l'existant, definition des user stories et du perimetre.
- Semaine 3 (13-02-26 au 18-02-26): Conception de l'architecture globale et du schema de donnees.
- Semaine 4 (19-02-26 au 24-02-26): Mise en place du socle backend (FastAPI, config, modeles).
- Semaine 5 (25-02-26 au 02-03-26): Authentification, roles et gestion des comptes utilisateurs.
- Semaine 6 (03-03-26 au 08-03-26): CRUD des modeles IA, recherche, filtres et pages detaillees.
- Semaine 7 (09-03-26 au 14-03-26): Parcours d'achat, gestion des licences et bibliotheque.
- Semaine 8 (15-03-26 au 20-03-26): Service de sandbox et validation des executions isolees.
- Semaine 9 (21-03-26 au 27-03-26): Initialisation du frontend (layout, routing, auth).
- Semaine 10 (28-03-26 au 03-04-26): UI marketplace (cartes, details, panier, wishlist).
- Semaine 11 (04-04-26 au 10-04-26): Espace developpeur (upload, statut, suivi).
- Semaine 12 (11-04-26 au 17-04-26): Back-office admin (moderation, notifications, rapports).
- Semaine 13 (18-04-26 au 24-04-26): Dockerisation, Nginx, variables d'environnement et deploiement.
- Semaine 14 (25-04-26 au 01-05-26): Tests, corrections, documentation et preparation de la soutenance.
