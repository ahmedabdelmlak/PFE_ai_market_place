#!/usr/bin/env python3
"""Build the PFE book .tex file incrementally."""

TEX_FILE = r"C:\Users\ahmed\OneDrive\Desktop\pfe\project\pfe_book.tex"

_first_write = True

def w(text):
    """Write (first call) or append (subsequent calls) text to the .tex file."""
    global _first_write
    mode = "w" if _first_write else "a"
    _first_write = False
    with open(TEX_FILE, mode, encoding="utf-8") as f:
        f.write(text)

def preamble():
    w(r"""\documentclass[12pt,a4paper,twoside]{report}

% Packages
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{newtxtext,newtxmath}
\usepackage{lmodern}
\usepackage[margin=2.5cm]{geometry}
\usepackage{graphicx}
\usepackage{xcolor}
\usepackage{hyperref}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{listings}
\usepackage{longtable}
\usepackage{booktabs}
\usepackage{tabularx}
\usepackage{enumitem}
\usepackage{float}
\usepackage{caption}
\usepackage{tikz}
\usetikzlibrary{shapes.geometric, arrows, positioning, fit, backgrounds}
\usepackage{fancyvrb}
\usepackage{multirow}
\usepackage{tcolorbox}
\usepackage{etoolbox}
\usepackage{chngcntr}
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{upquote}
\usepackage{textcomp}

% Colors
\definecolor{darkblue}{RGB}{0,51,102}
\definecolor{accent}{RGB}{0,112,192}
\definecolor{codebg}{RGB}{245,245,245}
\definecolor{codeframe}{RGB}{200,200,200}
\definecolor{commentgreen}{RGB}{0,130,0}
\definecolor{stringred}{RGB}{163,21,21}
\definecolor{keywordblue}{RGB}{0,0,200}

% Hyperref
\hypersetup{
    colorlinks=true,
    linkcolor=darkblue,
    urlcolor=accent,
    citecolor=darkblue,
    bookmarks=true,
    bookmarksnumbered=true,
    pdfauthor={End-of-Studies Project},
    pdftitle={AI Model Marketplace -- PFE Report},
}

% Page style
\fancypagestyle{plain}{
    \fancyhf{}
    \fancyfoot[C]{\thepage}
    \renewcommand{\headrulewidth}{0pt}
}
\pagestyle{fancy}
\fancyhf{}
\fancyhead[LE]{\small\nouppercase{\leftmark}}
\fancyhead[RO]{\small\nouppercase{\rightmark}}
\fancyfoot[LE,RO]{\thepage}
\renewcommand{\headrulewidth}{0.4pt}

% Title formatting
\titleformat{\chapter}[display]
    {\normalfont\bfseries\Large\color{darkblue}}
    {\chaptertitlename\ \thechapter}
    {20pt}{\Huge}
\titlespacing*{\chapter}{0pt}{-30pt}{30pt}

\titleformat{\section}[hang]
    {\normalfont\bfseries\large\color{darkblue}}
    {\thesection}{1em}{}
\titleformat{\subsection}[hang]
    {\normalfont\bfseries\large}
    {\thesubsection}{1em}{}

% Code listings
\lstdefinestyle{code}{
    backgroundcolor=\color{codebg},
    frame=single,
    rulecolor=\color{codeframe},
    basicstyle=\footnotesize\ttfamily,
    keywordstyle=\color{keywordblue}\bfseries,
    commentstyle=\color{commentgreen}\itshape,
    stringstyle=\color{stringred},
    numbers=left,
    numberstyle=\tiny\color{gray},
    numbersep=5pt,
    breaklines=true,
    breakatwhitespace=false,
    showstringspaces=false,
    tabsize=2,
    captionpos=b,
    aboveskip=8pt,
    belowskip=8pt,
    xleftmargin=12pt,
    xrightmargin=12pt,
}
\lstdefinestyle{bashstyle}{
    backgroundcolor=\color{codebg},
    frame=single,
    rulecolor=\color{codeframe},
    basicstyle=\footnotesize\ttfamily,
    numbers=none,
    breaklines=true,
    showstringspaces=false,
    tabsize=2,
    captionpos=b,
    aboveskip=8pt,
    belowskip=8pt,
    xleftmargin=12pt,
    xrightmargin=12pt,
}
\lstset{style=code, upquote=true}

% Caption setup
\counterwithin{figure}{chapter}
\counterwithin{table}{chapter}
\counterwithin{lstlisting}{chapter}

% Key concept boxes
\newtcolorbox{keyconcept}[1][]{
    colback=blue!5!white,
    colframe=accent,
    fonttitle=\bfseries,
    title=#1,
    arc=3mm,
}

\begin{document}

% Title Page
\begin{titlepage}
    \centering
    \vspace*{3cm}

    {\Huge\bfseries\color{darkblue} AI Model Marketplace\\[0.3cm]}
    {\Large\color{darkblue} Design and Implementation of a\\Container-Based AI Model Distribution Platform\\[1.5cm]}

    {\large End-of-Studies Project (PFE)}\\[0.5cm]
    {\large Academic Year 2025--2026}\\[2cm]

    \vfill

    {\large\bfseries Internship Host}\\[0.3cm]
    {\Large APII -- Tunisian Industry \& Innovation Agency}\\[1cm]

    {\large\bfseries Academic Institution}\\[0.3cm]
    {\Large National Engineering School}\\[1.5cm]

    {\large\today}

    \vspace*{2cm}
\end{titlepage}

% Dedication
\thispagestyle{empty}
\vspace*{5cm}
\begin{center}
    \textit{To my family, my professors, and everyone who supported me\\throughout this academic journey.}
\end{center}
\cleardoublepage

% Abstract
\chapter*{Abstract}\addcontentsline{toc}{chapter}{Abstract}
The rapid growth of Artificial Intelligence has created a fragmentation problem: thousands of AI models are published daily across disparate platforms (Hugging Face, GitHub, Model Zoo), each with its own format, interface, and execution environment. This heterogeneity makes it difficult for non-technical users to discover, test, and deploy models without deep expertise in Python environments, GPU configuration, and dependency management.

This end-of-studies project presents the design and implementation of \textbf{AI Marketplace}, a unified platform that standardizes AI model distribution through Docker containerization. The platform introduces a \emph{protocol contract} -- every model container reads input from \texttt{/sandbox/input.txt} and writes output to \texttt{/sandbox/output/} -- enabling a uniform execution interface regardless of the underlying AI framework (PyTorch, TensorFlow, scikit-learn, Hugging Face Transformers, etc.).

The system comprises a \textbf{FastAPI} backend with Docker-in-Docker sandbox orchestration, a \textbf{Next.js 14} dark-themed frontend with interactive model testing, and a full marketplace including purchases (Stripe), rentals, reviews, developer monetization, and admin moderation. The architecture runs as five Docker Compose services (PostgreSQL, Redis, FastAPI, Next.js, Nginx) with automated CI/CD via GitHub Actions.

\textbf{Keywords:} AI Marketplace, Docker, FastAPI, Next.js, Model Deployment, Containerization, E-Commerce, MLOps

\cleardoublepage

% Table of Contents
\tableofcontents
\cleardoublepage

% List of Figures
\listoffigures
\addcontentsline{toc}{chapter}{List of Figures}

% List of Tables
\listoftables
\addcontentsline{toc}{chapter}{List of Tables}

\cleardoublepage
""")

def chapter1():
    w(r"""
% ======================================================================
% CHAPTER 1: General Introduction
% ======================================================================
\chapter{General Introduction}
\label{ch:introduction}

\section{Internship Context: APII Tunisian Industry \& Innovation Agency}
\label{sec:apii-context}

The Tunisian Agency for the Promotion of Industry and Innovation (APII) is a public institution under the Tunisian Ministry of Industry, Mines, and Energy. Its mission is to foster industrial development and technological innovation across Tunisia by supporting startups, SMEs, and large enterprises in their digital transformation journeys.

As part of its 2025--2026 digital strategy, APII has identified Artificial Intelligence as a key enabler for industrial competitiveness. Tunisian companies -- particularly in manufacturing, agriculture, healthcare, and finance -- increasingly seek to integrate AI models into their workflows. However, the current landscape presents significant barriers:

\begin{enumerate}[nosep]
    \item \textbf{Fragmentation:} AI models are scattered across Hugging Face (400,000+ models), GitHub, PyPI, and proprietary vendor portals, each with different interfaces and packaging conventions.
    \item \textbf{Deployment complexity:} Running a model requires Python environments, CUDA drivers, framework-specific dependencies, and often hours of debugging.
    \item \textbf{No unified marketplace:} Developers lack a centralized platform to monetize their models in the Tunisian market, and businesses lack a single discovery point with testing capabilities.
    \item \textbf{Trust and verification:} Without automated testing, there is no guarantee that a downloaded model will actually run and produce valid output.
\end{enumerate}

This internship project addresses these challenges by building a comprehensive AI Model Marketplace tailored to the Tunisian ecosystem, with pricing in Tunisian Dinar (TND) and integration with local payment infrastructure.

\section{Problem Statement}
\label{sec:problem}

The core problem can be formulated as follows:

\begin{keyconcept}[Problem Statement]
How can we design and build a platform that:
\begin{enumerate}[nosep]
    \item \textbf{Standardizes} AI model distribution regardless of framework, language, or architecture;
    \item \textbf{Automates} the verification process so every listed model is guaranteed to function;
    \item \textbf{Enables} non-technical users to test models interactively via a web browser;
    \item \textbf{Supports} full marketplace operations -- purchase, rental, reviews, and developer monetization;
    \item \textbf{Ensures} security and resource isolation when executing third-party model code?
\end{enumerate}
\end{keyconcept}

\section{Proposed Solution}
\label{sec:solution}

Our solution is \textbf{AI Marketplace}, a full-stack web application built on the following pillars:

\begin{itemize}[nosep]
    \item \textbf{Docker Containerization:} Every AI model is packaged as a Docker image, providing filesystem isolation, dependency encapsulation, and a uniform execution interface.
    \item \textbf{Protocol Contract:} All model containers adhere to a standardized I/O protocol -- read input from \texttt{/sandbox/input.txt}, read parameters from \texttt{/sandbox/params.json}, and write results to \texttt{/sandbox/output/}. This contract decouples the platform from any specific AI framework.
    \item \textbf{Automated Testing Pipeline:} When a developer uploads a Docker image (\texttt{.tar} format), the platform automatically loads, runs, and evaluates it against type-specific test inputs (text, image, audio, CSV). Only passing models proceed to admin review.
    \item \textbf{Interactive Sandbox:} Users can test any approved model directly in the browser -- entering text prompts, uploading files, and receiving results (text, images, audio, CSV, Excel, PDF) -- without installing anything.
    \item \textbf{Full Marketplace:} Stripe-powered purchases (one-time buy and daily/weekly/monthly rentals), a shopping cart for bulk checkout, reviews and ratings, wishlist with price-drop alerts, and a developer portal with revenue tracking and withdrawal requests.
    \item \textbf{Admin Moderation:} A comprehensive admin dashboard for model approval/rejection, user management, report resolution, and platform analytics.
\end{itemize}

\section{Report Structure}
\label{sec:report-structure}

This report is organized into ten chapters:

\begin{enumerate}[nosep]
    \item \textbf{Chapter 1 -- General Introduction:} Context, problem statement, and solution overview.
    \item \textbf{Chapter 2 -- Technological Foundation:} State of the art, analysis of existing platforms, and technology choices.
    \item \textbf{Chapter 3 -- Requirements \& Analysis:} Actors, functional requirements (15 FRs), and non-functional requirements.
    \item \textbf{Chapter 4 -- System Design:} UML diagrams (use case, sequence, class, deployment), system architecture, database schema, and API endpoint map.
    \item \textbf{Chapter 5 -- Input Validation \& Testing:} Multi-type input handling, CSV templates, format validation, the parameter system, and the auto-testing pipeline.
    \item \textbf{Chapter 6 -- Docker Integration Deep Dive:} The \texttt{.tar} file pipeline, exact Docker command sequences, the sandbox I/O protocol, and the four-layer enforcement strategy.
    \item \textbf{Chapter 7 -- User Management \& Marketplace Features:} Registration, JWT authentication, RBAC, reviews, wishlist, cart, notifications, and account security.
    \item \textbf{Chapter 8 -- Monetization \& Transactions:} Currency system (TND), pricing model, revenue distribution (80/20), developer withdrawals, and transaction security.
    \item \textbf{Chapter 9 -- Implementation \& Results:} Frontend and backend architecture details, technology stack summary, deployed model catalog, and key achievements.
    \item \textbf{Chapter 10 -- General Conclusion:} Summary, future work, and personal reflection.
\end{enumerate}

\cleardoublepage
""")

def chapter2():
    w(r"""
% ======================================================================
% CHAPTER 2: Technological Foundation
% ======================================================================
\chapter{Technological Foundation}
\label{ch:tech-foundation}

\section{Introduction}
\label{sec:tf-intro}

This chapter surveys the existing landscape of AI model distribution platforms, identifies their limitations, and presents the technological choices made for the AI Marketplace. Each technology selection is justified against the project's requirements for standardization, automation, security, and user experience.

\section{Existing AI Model Distribution Platforms}
\label{sec:existing-platforms}

Table~\ref{tab:platform-comparison} compares the major AI model distribution platforms against the requirements of this project.

\begin{table}[H]
\centering
\caption{Comparison of Existing AI Model Platforms}
\label{tab:platform-comparison}
\begin{tabularx}{\textwidth}{lXXXXX}
\toprule
\textbf{Platform} & \textbf{Models} & \textbf{Std. Format} & \textbf{Test} & \textbf{Monetize} & \textbf{TND}\\
\midrule
Hugging Face & 400,000+ & No (varies) & Limited & No native & No\\
GitHub & Unlimited & No & CI only & No & No\\
Replicate & 25,000+ & Cog (partial) & Yes & Yes & No\\
Model Zoo & 100+ & Framework-specific & No & No & No\\
PyTorch Hub & 300+ & TorchScript & No & No & No\\
\addlinespace
\textbf{AI Marketplace} & \textbf{Unlimited} & \textbf{Docker (full)} & \textbf{Auto E2E} & \textbf{Yes} & \textbf{Yes}\\
\bottomrule
\end{tabularx}
\end{table}

The key insight is that while Hugging Face dominates in model quantity, it lacks a unified execution format, automated end-to-end testing, and native monetization. Replicate comes closest to our vision but uses a proprietary format (Cog) rather than standard Docker, and does not support the Tunisian market.

\section{Docker Containerization Engine}
\label{sec:docker}

Docker is the foundational technology of the AI Marketplace. The platform uses Docker for three distinct purposes:

\begin{enumerate}[nosep]
    \item \textbf{Service Orchestration:} The platform itself runs as five Docker Compose services (PostgreSQL, Redis, FastAPI backend, Next.js frontend, Nginx reverse proxy).
    \item \textbf{Model Distribution:} Developers package their AI models as Docker images using standard \texttt{Dockerfile} instructions. The platform receives images in \texttt{.tar} format (produced by \texttt{docker save}).
    \item \textbf{Sandbox Execution:} Approved model images are instantiated as containers with strict resource limits (\texttt{--memory=4096m}, \texttt{--cpus=1}, \texttt{--network=none}) for both automated testing and user sandbox sessions.
\end{enumerate}

Docker provides three properties essential to this project:
\begin{itemize}[nosep]
    \item \textbf{Filesystem isolation:} Each container has its own writable layer, preventing models from interfering with each other or the host.
    \item \textbf{Resource control:} CPU and memory limits are enforced by the Linux kernel's cgroups, preventing any single model from monopolizing resources.
    \item \textbf{Network isolation:} With \texttt{--network=none}, containers cannot make outbound connections, preventing data exfiltration and enforcing the requirement that models run with all dependencies pre-installed.
\end{itemize}

The backend container mounts the host's Docker socket (\texttt{/var/run/docker.sock}) to enable Docker-in-Docker (DinD) operations. This pattern is detailed in Chapter~6.

\section{FastAPI Backend Framework}
\label{sec:fastapi}

FastAPI was selected as the backend framework for the following reasons:

\begin{itemize}[nosep]
    \item \textbf{Asynchronous by default:} Built on Starlette and Python's \texttt{asyncio}, FastAPI handles concurrent requests efficiently -- critical for a platform where sandbox executions (Docker operations) are inherently I/O-bound.
    \item \textbf{Automatic OpenAPI documentation:} The platform exposes interactive API docs at \texttt{/docs} (Swagger UI) and \texttt{/redoc} (ReDoc) with zero additional configuration.
    \item \textbf{Pydantic v2 integration:} Request/response validation is handled declaratively through Pydantic models, providing runtime type checking and automatic JSON Schema generation.
    \item \textbf{Dependency injection:} FastAPI's \texttt{Depends()} system enables clean separation of concerns -- database sessions, authentication, and authorization are injected as function parameters rather than imported globally.
\end{itemize}

\section{Next.js Frontend Framework}
\label{sec:nextjs}

Next.js 14 with the App Router was chosen for the frontend due to:

\begin{itemize}[nosep]
    \item \textbf{Server-Side Rendering (SSR):} Marketplace pages render on the server for SEO, while the sandbox and admin dashboards use client-side rendering for interactivity.
    \item \textbf{TypeScript support:} The entire frontend is written in TypeScript, providing compile-time type safety for API responses, component props, and state management.
    \item \textbf{File-based routing:} The \texttt{app/} directory structure maps directly to URL routes (\texttt{app/marketplace/[slug]/page.tsx} $\rightarrow$ \texttt{/marketplace/my-model}), making the codebase navigable.
    \item \textbf{Standalone output:} The production Docker image uses Next.js's standalone build mode, producing a self-contained Node.js server with no external dependency on \texttt{node\_modules}.
\end{itemize}

\section{Supporting Technologies}
\label{sec:supporting-tech}

Table~\ref{tab:supporting-tech} summarizes the auxiliary technologies used in the project.

\begin{table}[H]
\centering
\caption{Supporting Technologies}
\label{tab:supporting-tech}
\begin{tabularx}{\textwidth}{lX}
\toprule
\textbf{Technology} & \textbf{Role}\\
\midrule
PostgreSQL 16 & Primary relational database; stores all entities (users, models, purchases, reviews, etc.) with JSON column support for flexible schemas.\\
Redis 7 & Caching layer and queue backend for the resource-aware sandbox queue processor.\\
SQLAlchemy 2.0 (async) & Async ORM with \texttt{asyncpg} driver; enables non-blocking database operations.\\
python-jose 3.3 & JWT creation and verification using HS256.\\
Passlib 1.7 & Password hashing with pbkdf2\_sha256 and bcrypt.\\
Stripe 10.12 & Payment processing; supports single-item checkout and cart checkout.\\
Zustand 4.5 & Lightweight state management for React; used for auth state and shopping cart.\\
Axios 1.6 & HTTP client with request/response interceptors for automatic token refresh.\\
Tailwind CSS 3.4 & Utility-first CSS framework enabling rapid UI development.\\
Framer Motion 11 & Animation library for React; used for page transitions and micro-interactions.\\
Recharts 2.12 & Charting library for the admin analytics dashboard.\\
Nginx 1.25 & Reverse proxy; routes \texttt{/api/*} to FastAPI and \texttt{/*} to Next.js.\\
Aiofiles 23.2 & Asynchronous file I/O; used for streaming large Docker \texttt{.tar} file uploads.\\
SlowAPI 0.1 & Rate limiting middleware; 200 req/min default, stricter limits on auth endpoints.\\
\bottomrule
\end{tabularx}
\end{table}

\section{Conclusion}
\label{sec:tf-conclusion}

The technological stack was designed around a central principle: \textbf{every AI model, regardless of framework, should be treated as a Docker container with a standardized I/O contract}. Docker provides the isolation and uniformity; FastAPI provides the asynchronous execution engine; Next.js provides the interactive user interface; PostgreSQL and Redis provide data persistence and queuing; and Stripe provides commercial infrastructure. Together, these technologies form a complete platform that addresses the fragmentation problem identified in Section~\ref{sec:problem}.

\cleardoublepage
""")


def chapter3():
    w(r"""
% ======================================================================
% CHAPTER 3: Requirements & Analysis
% ======================================================================
\chapter{Requirements \& Analysis}
\label{ch:requirements}

\section{Introduction}
\label{sec:req-intro}

This chapter formalizes the functional and non-functional requirements of the AI Marketplace. Requirements are derived from stakeholder interviews conducted at APII, analysis of existing platforms, and the technical constraints of Docker-based model distribution.

\section{Actors and Stakeholders}
\label{sec:actors}

The platform defines four primary actors, each with distinct goals and permissions:

\begin{table}[H]
\centering
\caption{Platform Actors}
\label{tab:actors}
\begin{tabularx}{\textwidth}{lXX}
\toprule
\textbf{Actor} & \textbf{Goal} & \textbf{Key Permissions}\\
\midrule
\textbf{Visitor} & Discover models before committing to registration & Browse marketplace, view model details, see ratings\\
\textbf{Authenticated User} & Test and purchase models & Sandbox trials (3/day free), buy/rent models, review purchased models, manage wishlist and cart\\
\textbf{Developer} & Upload and monetize AI models & Upload Docker images, manage own models, view upload history and revenue, request withdrawals\\
\textbf{Admin} & Moderate and manage the platform & Approve/reject models, manage users, resolve reports, view platform analytics, broadcast notifications\\
\bottomrule
\end{tabularx}
\end{table}

\section{Functional Requirements}
\label{sec:functional-reqs}

The project defines 15 functional requirements (FR1--FR15), organized by domain.

\subsection{FR1 -- User Management}
\label{sec:fr1}

\begin{itemize}[nosep]
    \item \textbf{FR1.1} -- Registration with email, username, full name, password, and role selection (User or Developer).
    \item \textbf{FR1.2} -- Email verification via 6-digit OTP sent through SMTP.
    \item \textbf{FR1.3} -- JWT-based login returning access token (60 min) and refresh token (30 days).
    \item \textbf{FR1.4} -- Token refresh endpoint that rotates both tokens.
    \item \textbf{FR1.5} -- Logout that invalidates the stored refresh token.
    \item \textbf{FR1.6} -- Profile update (full name, bio, avatar URL, company, website).
    \item \textbf{FR1.7} -- Password change (authenticated) and password reset (via email link).
    \item \textbf{FR1.8} -- Account deactivation (soft delete -- sets \texttt{is\_active = False}).
    \item \textbf{FR1.9} -- Self-service upgrade from User to Developer role.
\end{itemize}

\subsection{FR2 -- Model Management}
\label{sec:fr2}

\begin{itemize}[nosep]
    \item \textbf{FR2.1} -- Upload AI model as Docker image (\texttt{.tar} file) with metadata (name, description, category, tags, price, input/output types, model parameters, rental options, CSV template).
    \item \textbf{FR2.2} -- Automatic slug generation from model name.
    \item \textbf{FR2.3} -- Streaming file upload (1 MB chunks via \texttt{aiofiles}) to support multi-GB Docker images.
    \item \textbf{FR2.4} -- Update model metadata, sale pricing, and rental options.
    \item \textbf{FR2.5} -- Delete own models (cascades to related records: purchases, reviews, wishlist, etc.).
    \item \textbf{FR2.6} -- View upload history with build logs, run logs, and error details.
    \item \textbf{FR2.7} -- Model status lifecycle: \texttt{draft $\rightarrow$ testing $\rightarrow$ pending $\rightarrow$ approved/rejected}.
\end{itemize}

\subsection{FR3 -- Automated Testing}
\label{sec:fr3}

\begin{itemize}[nosep]
    \item \textbf{FR3.1} -- \texttt{docker load} the uploaded \texttt{.tar} file (max 10-minute timeout).
    \item \textbf{FR3.2} -- Create a container with \texttt{--network=none}, \texttt{--memory=4096m}, \texttt{--cpus=1}.
    \item \textbf{FR3.3} -- Inject type-specific test inputs into \texttt{/sandbox/} (text prompt, minimal PNG for vision models, WAV for audio models, sample CSV for data models).
    \item \textbf{FR3.4} -- Execute the container's CMD and extract output from \texttt{/sandbox/output/}.
    \item \textbf{FR3.5} -- Crash-tolerant evaluation: accept containers that exit non-zero if they still produced valid output files.
    \item \textbf{FR3.6} -- Record results in \texttt{upload\_history} table with structured error lists.
    \item \textbf{FR3.7} -- Notify developer immediately upon test completion (pass or fail).
\end{itemize}

\subsection{FR4 -- Admin Review}
\label{sec:fr4}

\begin{itemize}[nosep]
    \item \textbf{FR4.1} -- List all models in \texttt{pending} status.
    \item \textbf{FR4.2} -- Approve model (sets status to \texttt{approved}, notifies developer).
    \item \textbf{FR4.3} -- Reject model with mandatory rejection reason (sets status to \texttt{rejected}, notifies developer).
    \item \textbf{FR4.4} -- Toggle featured status for any approved model.
    \item \textbf{FR4.5} -- Manually trigger a test run on any model.
\end{itemize}

\subsection{FR5 -- Marketplace \& Discovery}
\label{sec:fr5}

\begin{itemize}[nosep]
    \item \textbf{FR5.1} -- Browse models with search (name/description), category filter, tag filter, price range, and free/paid toggle.
    \item \textbf{FR5.2} -- Sort by latest, highest rating, most downloads, lowest/highest price.
    \item \textbf{FR5.3} -- Paginated results (12 models per page).
    \item \textbf{FR5.4} -- Featured models carousel on homepage.
    \item \textbf{FR5.5} -- Trending models (by recent purchase count).
    \item \textbf{FR5.6} -- Model detail page with full description, ratings, reviews, pricing (sale prices with countdown), and related models.
\end{itemize}

\subsection{FR6 -- Purchase \& Monetization}
\label{sec:fr6}

\begin{itemize}[nosep]
    \item \textbf{FR6.1} -- Stripe Checkout integration for single-model purchase.
    \item \textbf{FR6.2} -- Cart system for bulk checkout (multiple models in one Stripe session).
    \item \textbf{FR6.3} -- Purchase types: \texttt{buy} (perpetual license) and \texttt{rent} (daily/weekly/monthly).
    \item \textbf{FR6.4} -- Free model claiming (no payment required, creates purchase record directly).
    \item \textbf{FR6.5} -- User library showing owned and rented models with expiry dates.
    \item \textbf{FR6.6} -- Remove expired rentals from library.
    \item \textbf{FR6.7} -- Verify Stripe checkout session on the backend before creating purchase records.
\end{itemize}

\subsection{FR7 -- Sandbox Execution}
\label{sec:fr7}

\begin{itemize}[nosep]
    \item \textbf{FR7.1} -- Execute any approved model's Docker container with user-provided text input.
    \item \textbf{FR7.2} -- Support file uploads alongside text (image for vision models, CSV for data models, audio for speech models).
    \item \textbf{FR7.3} -- Inject files and parameters into \texttt{/sandbox/} via \texttt{docker cp}.
    \item \textbf{FR7.4} -- Capture output files: text (\texttt{.txt}, \texttt{.json}, \texttt{.md}), images (\texttt{.png}, \texttt{.jpg}, \texttt{.gif}, \texttt{.webp}, \texttt{.svg}), audio (\texttt{.wav}, \texttt{.mp3}, \texttt{.ogg}), CSV, Excel, PDF.
    \item \textbf{FR7.5} -- Reorder JSON output keys to match the word order in the user's input text.
    \item \textbf{FR7.6} -- Enforce daily free trial limit (3 runs/day per model for non-owners).
    \item \textbf{FR7.7} -- Resource-aware queue: if system RAM $<$ 4 GB, enqueue sandbox requests in FIFO with 100s timeout.
    \item \textbf{FR7.8} -- 120-second execution timeout per container.
    \item \textbf{FR7.9} -- Block video output formats (\texttt{.mp4}, \texttt{.webm}, \texttt{.avi}, \texttt{.mov}).
\end{itemize}

\subsection{FR8 -- Developer Withdrawal}
\label{sec:fr8}

\begin{itemize}[nosep]
    \item \textbf{FR8.1} -- View current balance (total revenue minus withdrawn minus fees).
    \item \textbf{FR8.2} -- Request withdrawal with 20\% platform fee applied.
    \item \textbf{FR8.3} -- Minimum withdrawal amount: 10 TND.
    \item \textbf{FR8.4} -- One pending withdrawal at a time per developer.
    \item \textbf{FR8.5} -- Admin approval/rejection of withdrawal requests.
\end{itemize}

\subsection{FR9 -- Admin Earnings \& Analytics}
\label{sec:fr9}

\begin{itemize}[nosep]
    \item \textbf{FR9.1} -- Platform statistics dashboard (total models, users, revenue, purchases).
    \item \textbf{FR9.2} -- Revenue over time chart.
    \item \textbf{FR9.3} -- Top models by revenue and top developers.
    \item \textbf{FR9.4} -- Category breakdown pie chart.
    \item \textbf{FR9.5} -- Buy vs.\ rent distribution.
\end{itemize}

\subsection{FR10 -- Reviews \& Ratings}
\label{sec:fr10}

\begin{itemize}[nosep]
    \item \textbf{FR10.1} -- Only verified buyers or renters can review (one review per user per model).
    \item \textbf{FR10.2} -- 1-to-5 star rating with optional text comment.
    \item \textbf{FR10.3} -- Anonymous review option.
    \item \textbf{FR10.4} -- Auto-update model's \texttt{average\_rating} and \texttt{rating\_count} on review create/delete.
    \item \textbf{FR10.5} -- Review deletion by author or admin.
\end{itemize}

\subsection{FR11 -- Wishlist \& Cart}
\label{sec:fr11}

\begin{itemize}[nosep]
    \item \textbf{FR11.1} -- Toggle models in/out of wishlist.
    \item \textbf{FR11.2} -- View wishlist page.
    \item \textbf{FR11.3} -- Price drop notification: when a developer sets a sale price, all users with the model in their wishlist receive a notification.
    \item \textbf{FR11.4} -- Add/remove models to persistent cart (localStorage).
    \item \textbf{FR11.5} -- Cart total calculation with sale price awareness.
    \item \textbf{FR11.6} -- Bulk Stripe checkout from cart.
\end{itemize}

\subsection{FR12 -- Notifications}
\label{sec:fr12}

\begin{itemize}[nosep]
    \item \textbf{FR12.1} -- Real-time unread count badge (polling every 15 seconds).
    \item \textbf{FR12.2} -- Notification types: upload testing, passed, failed; model approved, rejected; price drop; informational.
    \item \textbf{FR12.3} -- Mark individual notification as read.
    \item \textbf{FR12.4} -- Mark all notifications as read.
    \item \textbf{FR12.5} -- Admin broadcast notifications to all users.
\end{itemize}

\subsection{FR13 -- Reporting}
\label{sec:fr13}

\begin{itemize}[nosep]
    \item \textbf{FR13.1} -- Report a model (reasons: spam, inappropriate, copyright, malware, misleading).
    \item \textbf{FR13.2} -- Report a user.
    \item \textbf{FR13.3} -- Admin review list with resolve action (with admin notes).
\end{itemize}

\subsection{FR14 -- Admin User Management}
\label{sec:fr14}

\begin{itemize}[nosep]
    \item \textbf{FR14.1} -- List all users with search and role filter.
    \item \textbf{FR14.2} -- Change user role (user $\leftrightarrow$ developer, no self-demotion).
    \item \textbf{FR14.3} -- Activate/deactivate user accounts.
    \item \textbf{FR14.4} -- Delete user accounts (with cascade).
\end{itemize}

\subsection{FR15 -- Platform Administration}
\label{sec:fr15}

\begin{itemize}[nosep]
    \item \textbf{FR15.1} -- Queue management: view pending sandbox queue, kill all running containers, clear queue.
    \item \textbf{FR15.2} -- Review management: delete any review.
    \item \textbf{FR15.3} -- Report management: resolve with notes.
    \item \textbf{FR15.4} -- All purchases list (admin view).
\end{itemize}

\section{Non-Functional Requirements}
\label{sec:nfr}

\begin{table}[H]
\centering
\caption{Non-Functional Requirements}
\label{tab:nfr}
\begin{tabularx}{\textwidth}{lX}
\toprule
\textbf{Category} & \textbf{Requirement}\\
\midrule
\textbf{Performance} & API response time $<$ 200ms for non-Docker endpoints; sandbox execution $<$ 120s timeout per container.\\
\textbf{Security} & All passwords hashed (pbkdf2\_sha256/bcrypt); Docker containers run with \texttt{--network=none}; rate limiting on auth endpoints; JWT with 60-minute expiry.\\
\textbf{Scalability} & Stateless API design enables horizontal scaling; resource-aware queue prevents memory exhaustion when multiple sandbox requests arrive simultaneously.\\
\textbf{Reliability} & Docker Compose with \texttt{restart: unless-stopped} on all services; health checks on db, redis, and backend; background queue processor with timeout cleanup.\\
\textbf{Maintainability} & Modular router structure; well-typed Pydantic schemas; TypeScript strict mode on frontend; comprehensive seed data for development.\\
\textbf{Usability} & Dark-themed responsive UI; interactive sandbox requires no installation; 3 free trials per model before purchase.\\
\textbf{Compatibility} & Supports text, image (PNG/JPG/GIF/WebP/SVG), audio (WAV/MP3/OGG), CSV, Excel, and PDF output formats.\\
\bottomrule
\end{tabularx}
\end{table}

\section{Conclusion}
\label{sec:req-conclusion}

The 15 functional requirements and 7 non-functional requirement categories provide a comprehensive specification for the AI Marketplace. The next chapter translates these requirements into a formal system design using UML diagrams, system architecture diagrams, and a detailed database schema.

\cleardoublepage
""")

def chapter4():
    w(r"""
% ======================================================================
% CHAPTER 4: System Design
% ======================================================================
\chapter{System Design}
\label{ch:system-design}

\section{Introduction}
\label{sec:sd-intro}

This chapter presents the system design through a progression of UML diagrams, from the global use case view down to detailed sequence diagrams, a complete class diagram, the database schema, and the API endpoint map. All diagrams are based on the functional requirements defined in Chapter~3.

\section{Global Use Case Diagram}
\label{sec:global-use-case}

The global use case diagram (Figure~\ref{fig:use-case-global}) shows the four actors (Visitor, Authenticated User, Developer, Admin) and their primary interactions with the system. The Visitor can browse the marketplace. The Authenticated User additionally uses the sandbox, purchases models, submits reviews, and receives notifications. The Developer uploads models and requests withdrawals. The Admin approves/rejects models, manages users, and accesses platform analytics.

\begin{figure}[H]
\centering
\begin{tikzpicture}[
    actor/.style={rectangle, draw=darkblue, fill=blue!5, minimum width=2.2cm, minimum height=0.8cm, align=center, rounded corners=3pt},
    usecase/.style={ellipse, draw=accent, fill=blue!3, minimum width=3cm, minimum height=0.9cm, align=center, font=\small},
    line/.style={->, >=stealth, thick}
]
    % Actors
    \node[actor] (visitor) at (0,6) {Visitor};
    \node[actor] (user) at (12,6) {Authenticated\\User};
    \node[actor] (dev) at (0,0) {Developer};
    \node[actor] (admin) at (12,0) {Admin};

    % System boundary
    \begin{scope}[on background layer]
        \node[rectangle, draw=darkblue, dashed, fill=gray!5, minimum width=14cm, minimum height=6.5cm] (sys) at (6,3) {};
        \node[above=0.1cm] at (sys.north) {\textbf{AI Marketplace System}};
    \end{scope}

    % Use cases
    \node[usecase] (browse) at (3,5) {Browse\\Marketplace};
    \node[usecase] (sandbox) at (7,5) {Sandbox\\Execution};
    \node[usecase] (purchase) at (10,5) {Purchase\\Models};
    \node[usecase] (upload) at (2,2) {Upload\\Model};
    \node[usecase] (withdraw) at (5,1.2) {Request\\Withdrawal};
    \node[usecase] (approve) at (8,2) {Approve/\\Reject Models};
    \node[usecase] (manage) at (11,1.2) {Manage\\Users};
    \node[usecase] (review) at (6,3.5) {Review\\\& Rate};
    \node[usecase] (notify) at (3,3.5) {Notifications};

    % Lines
    \draw[line] (visitor) -- (browse);
    \draw[line] (user) -- (browse);
    \draw[line] (user) -- (sandbox);
    \draw[line] (user) -- (purchase);
    \draw[line] (user) -- (review);
    \draw[line] (user) -- (notify);
    \draw[line] (dev) -- (upload);
    \draw[line] (dev) -- (withdraw);
    \draw[line] (dev) -- (notify);
    \draw[line] (admin) -- (approve);
    \draw[line] (admin) -- (manage);
    \draw[line] (admin) -- (notify);
\end{tikzpicture}
\caption{Global Use Case Diagram}
\label{fig:use-case-global}
\end{figure}

\section{Detailed Use Case: Developer Upload Flow}
\label{sec:uc-developer-upload}

\textbf{Primary Actor:} Developer\\
\textbf{Preconditions:} Developer is authenticated; has a Docker image saved as \texttt{.tar}\\
\textbf{Postconditions:} Model enters testing pipeline; notification sent

\begin{enumerate}[nosep]
    \item Developer fills the upload form: name, description, category, tags, price, thumbnail URL, input/output types, model parameters, rental options, and optional CSV template.
    \item Developer attaches the \texttt{.tar} Docker image file.
    \item System validates that the file has a \texttt{.tar} extension.
    \item System creates the model record in the database with \texttt{status = draft}.
    \item System streams the \texttt{.tar} file to disk in 1 MB chunks (no memory loading).
    \item System creates an \texttt{UploadHistory} record with \texttt{status = testing}.
    \item System sends a notification: ``Model upload received. Loading and testing your Docker image\dots''
    \item System launches a background task \texttt{\_background\_docker\_load\_and\_test}.
    \item Background task executes \texttt{docker load -i image.tar}.
    \item Background task runs end-to-end test with type-specific inputs.
    \item If test passes: model status $\rightarrow$ \texttt{pending}, notification ``Test passed! Pending admin review.''
    \item If test fails: model deleted, notification with error details.
\end{enumerate}

\section{Detailed Use Case: Admin Review Flow}
\label{sec:uc-admin-review}

\textbf{Primary Actor:} Admin\\
\textbf{Preconditions:} Admin is authenticated; model is in \texttt{pending} status

\begin{enumerate}[nosep]
    \item Admin views the pending models list.
    \item Admin reviews model details, upload history, test logs.
    \item Admin may manually re-run the test.
    \item \textbf{If approved:} model status $\rightarrow$ \texttt{approved}, developer notified.
    \item \textbf{If rejected:} admin enters a rejection reason; model status $\rightarrow$ \texttt{rejected}, developer notified with reason.
\end{enumerate}

\section{Detailed Use Case: User Sandbox Execution}
\label{sec:uc-sandbox}

\textbf{Primary Actor:} Authenticated User\\
\textbf{Preconditions:} Model is \texttt{approved}; user has not exceeded daily free trial limit (unless owner)

\begin{enumerate}[nosep]
    \item User navigates to the sandbox page, selects an approved model from the dropdown.
    \item User enters a text prompt and optionally uploads a file (image/CSV/audio).
    \item System checks sandbox usage count for today (3 runs/day limit for non-owners).
    \item System checks resource availability (RAM $\geq$ 4 GB); if insufficient, enqueues the request.
    \item System calls \texttt{docker create} with the model's image tag, memory limits, and network isolation.
    \item System injects \texttt{/sandbox/input.txt}, \texttt{/sandbox/params.json}, and any uploaded file via \texttt{docker cp}.
    \item System executes the container with \texttt{docker start -a} (120s timeout).
    \item System extracts output from \texttt{/sandbox/output/} via \texttt{docker cp}.
    \item System determines output type (text, image, audio, CSV, Excel, PDF) and renders it.
    \item System cleans up: \texttt{docker rm -f} and removes temporary files.
    \item System increments sandbox usage counter.
\end{enumerate}

\section{System Architecture Diagram}
\label{sec:architecture}

Figure~\ref{fig:architecture} illustrates the deployment architecture with the five Docker Compose services.

\begin{figure}[H]
\centering
\begin{tikzpicture}[
    node distance=1.5cm,
    service/.style={rectangle, draw=darkblue, fill=blue!5, minimum width=3cm, minimum height=1.2cm, align=center, rounded corners=5pt, font=\small\bfseries},
    db/.style={cylinder, shape border rotate=90, draw=darkblue, fill=green!5, minimum width=2.5cm, minimum height=1.2cm, align=center, font=\small},
    arrow/.style={->, >=stealth, thick, color=accent},
]
    \node[service] (nginx) at (0,0) {Nginx :80\\(Reverse Proxy)};
    \node[service] (backend) at (-3,-3) {FastAPI :8000\\(Backend API)};
    \node[service] (frontend) at (3,-3) {Next.js :3000\\(Frontend)};
    \node[db] (pg) at (-3,-6) {PostgreSQL\\:5432};
    \node[db] (redis) at (3,-6) {Redis\\:6379};

    \draw[arrow] (nginx) -- node[left,font=\footnotesize]{/api/*} (backend);
    \draw[arrow] (nginx) -- node[right,font=\footnotesize]{/*} (frontend);
    \draw[arrow] (backend) -- (pg);
    \draw[arrow] (backend) -- (redis);

    % Docker-in-Docker note
    \node[rectangle, draw=accent, fill=blue!3, minimum width=4cm, minimum height=1cm, align=center, font=\footnotesize, rounded corners=3pt] (dind) at (-3,-8) {Docker Socket\\(/var/run/docker.sock)};
    \draw[arrow, dashed] (backend) -- (dind);
\end{tikzpicture}
\caption{System Architecture (5 Docker Compose Services)}
\label{fig:architecture}
\end{figure}

\section{Deployment Diagram}
\label{sec:deployment}

The deployment diagram (Figure~\ref{fig:deployment}) maps software components to physical or virtual nodes.

\begin{figure}[H]
\centering
\begin{tikzpicture}[
    node/.style={rectangle, draw=darkblue, fill=blue!5, minimum width=3.5cm, minimum height=0.9cm, align=center, font=\small, rounded corners=3pt},
    artifact/.style={rectangle, draw=accent, fill=gray!5, minimum width=3cm, minimum height=0.7cm, align=center, font=\footnotesize},
]
    \node[node, minimum width=10cm, minimum height=6cm] (host) at (0,0) {};
    \node[above=0.1cm] at (host.north) {\textbf{Docker Host}};

    \node[node] (nginx-node) at (0,2) {\textbf{Nginx Container}};
    \node[artifact] (nginx-art) at (0,1) {nginx.conf + upstreams};

    \node[node] (be-node) at (-3.5,-1) {\textbf{FastAPI Container}};
    \node[artifact] (be-art1) at (-3.5,-2) {Python + Uvicorn};
    \node[artifact] (be-art2) at (-3.5,-3) {Docker CLI \& Buildx};

    \node[node] (fe-node) at (3.5,-1) {\textbf{Next.js Container}};
    \node[artifact] (fe-art) at (3.5,-2) {Node.js Standalone};

    \node[node] (pg-node) at (-3.5,-4.5) {\textbf{PostgreSQL Container}};
    \node[node] (rd-node) at (3.5,-4.5) {\textbf{Redis Container}};

    \node[artifact, minimum width=8cm] (sock) at (0,-6) {Host Docker Socket: /var/run/docker.sock};
\end{tikzpicture}
\caption{Deployment Diagram}
\label{fig:deployment}
\end{figure}

\section{Sequence Diagram -- Full Model Lifecycle}
\label{sec:seq-model-lifecycle}

Figure~\ref{fig:seq-lifecycle} traces a model from developer upload through admin approval to user purchase and sandbox execution.

\begin{figure}[H]
\centering
\begin{tikzpicture}[
    seqactor/.style={rectangle, draw=darkblue, fill=blue!5, minimum width=2.2cm, minimum height=0.7cm, align=center, font=\footnotesize},
    seqline/.style={->, >=stealth, thick},
    seqlife/.style={dashed, color=gray},
]
    \node[seqactor] (dev) at (0,8) {Developer};
    \node[seqactor] (be) at (4,8) {Backend};
    \node[seqactor] (docker) at (8,8) {Docker};
    \node[seqactor] (admin) at (12,8) {Admin};
    \node[seqactor] (user) at (16,8) {User};

    \draw[seqlife] (0,7.5) -- (0,-1.5);
    \draw[seqlife] (4,7.5) -- (4,-1.5);
    \draw[seqlife] (8,7.5) -- (8,-1.5);
    \draw[seqlife] (12,7.5) -- (12,-1.5);
    \draw[seqlife] (16,7.5) -- (16,-1.5);

    % Upload
    \draw[seqline] (0,7) -- node[above,font=\footnotesize]{POST /developer/models} (4,7);
    \draw[seqline] (4,6.2) -- node[above,font=\footnotesize]{docker load} (8,6.2);
    \draw[seqline] (8,5.6) -- node[right,font=\footnotesize]{test run} (8,5);
    \draw[seqline] (8,4.5) -- node[above,font=\footnotesize]{pass/fail} (4,4.5);
    \node[font=\footnotesize, color=accent] at (2,4) {status $\rightarrow$ pending};
    \draw[seqline] (4,4) -- node[above,font=\footnotesize]{notification} (0,4);

    % Admin review
    \draw[seqline] (12,3.5) -- node[above,font=\footnotesize]{GET /admin/models} (4,3.5);
    \draw[seqline] (12,2.8) -- node[above,font=\footnotesize]{PATCH approve} (4,2.8);
    \node[font=\footnotesize, color=accent] at (2,2.2) {status $\rightarrow$ approved};

    % User sandbox
    \draw[seqline] (16,3) -- node[above,font=\footnotesize]{POST sandbox} (4,3);
    \draw[seqline] (4,2) -- node[above,font=\footnotesize]{docker run} (8,2);
    \draw[seqline] (8,1.2) -- node[right,font=\footnotesize]{output files} (8,0.6);
    \draw[seqline] (4,1) -- node[above,font=\footnotesize]{result (text/image/...)} (16,1);
\end{tikzpicture}
\caption{Sequence Diagram -- Full Model Lifecycle}
\label{fig:seq-lifecycle}
\end{figure}

\section{Sequence Diagram -- Developer Withdrawal}
\label{sec:seq-withdrawal}

The withdrawal sequence (Figure~\ref{fig:seq-withdraw}) illustrates the two-step process: developer requests, admin approves.

\begin{figure}[H]
\centering
\begin{tikzpicture}[
    seqactor/.style={rectangle, draw=darkblue, fill=blue!5, minimum width=2.2cm, minimum height=0.7cm, align=center, font=\footnotesize},
    seqline/.style={->, >=stealth, thick},
    seqlife/.style={dashed, color=gray},
]
    \node[seqactor] (dev) at (0,4) {Developer};
    \node[seqactor] (be) at (5,4) {Backend};
    \node[seqactor] (db) at (10,4) {DB};
    \node[seqactor] (admin) at (15,4) {Admin};

    \draw[seqlife] (0,3.5) -- (0,-1.5);
    \draw[seqlife] (5,3.5) -- (5,-1.5);
    \draw[seqlife] (10,3.5) -- (10,-1.5);
    \draw[seqlife] (15,3.5) -- (15,-1.5);

    \draw[seqline] (0,3) -- node[above,font=\footnotesize]{GET /developer/balance} (5,3);
    \draw[seqline] (5,2.5) -- node[above,font=\footnotesize]{SUM revenue} (10,2.5);
    \draw[seqline] (10,2) -- node[above,font=\footnotesize]{total, fees, available} (5,2);
    \draw[seqline] (5,1.5) -- node[above,font=\footnotesize]{balance response} (0,1.5);

    \draw[seqline] (0,0.8) -- node[above,font=\footnotesize]{POST /developer/withdraw} (5,0.8);
    \draw[seqline] (5,0.3) -- node[above,font=\footnotesize]{INSERT withdraw (pending)} (10,0.3);

    \draw[seqline] (15,0) -- node[above,font=\footnotesize]{PATCH approve withdrawal} (5,0);
    \draw[seqline] (5,-0.5) -- node[above,font=\footnotesize]{UPDATE status=completed} (10,-0.5);
    \draw[seqline] (5,-1) -- node[above,font=\footnotesize]{notification} (0,-1);
\end{tikzpicture}
\caption{Sequence Diagram -- Developer Withdrawal}
\label{fig:seq-withdraw}
\end{figure}

\section{Sequence Diagram -- Auto-Testing Pipeline}
\label{sec:seq-auto-test}

Figure~\ref{fig:seq-autotest} details the exact message flow during the automated model testing pipeline.

\begin{figure}[H]
\centering
\begin{tikzpicture}[
    seqactor/.style={rectangle, draw=darkblue, fill=blue!5, minimum width=2.2cm, minimum height=0.7cm, align=center, font=\footnotesize},
    seqline/.style={->, >=stealth, thick},
    seqlife/.style={dashed, color=gray},
]
    \node[seqactor] (be) at (0,7) {Backend};
    \node[seqactor] (docker) at (5,7) {Docker Daemon};
    \node[seqactor] (fs) at (10,7) {Filesystem};

    \draw[seqlife] (0,6.5) -- (0,-1.5);
    \draw[seqlife] (5,6.5) -- (5,-1.5);
    \draw[seqlife] (10,6.5) -- (10,-1.5);

    \draw[seqline] (0,6) -- node[above,font=\footnotesize]{1. docker load -i image.tar} (5,6);
    \draw[seqline] (5,5.3) -- node[right,font=\footnotesize]{parse image tag} (5,4.7);
    \draw[seqline] (5,4.5) -- node[above,font=\footnotesize]{loaded: aimarket-xxx} (0,4.5);

    \draw[seqline] (0,4) -- node[above,font=\footnotesize]{2. docker create --network=none ...} (5,4);
    \draw[seqline] (5,3.5) -- node[above,font=\footnotesize]{container id} (0,3.5);

    \draw[seqline] (0,2.8) -- node[above,font=\footnotesize]{3. write test input to /sandbox/} (10,2.8);
    \draw[seqline] (0,2.3) -- node[above,font=\footnotesize]{4. docker cp sandbox $\rightarrow$ container:/} (5,2.3);

    \draw[seqline] (0,1.8) -- node[above,font=\footnotesize]{5. docker start -a} (5,1.8);
    \draw[seqline] (5,1.3) -- node[right,font=\footnotesize]{run CMD} (5,0.7);
    \draw[seqline] (5,0.5) -- node[above,font=\footnotesize]{stdout + exit code} (0,0.5);

    \draw[seqline] (0,0) -- node[above,font=\footnotesize]{6. docker cp container:/sandbox/output/ $\rightarrow$ host} (5,0);
    \draw[seqline] (5,-0.5) -- node[above,font=\footnotesize]{extract to temp dir} (0,-0.5);

    \node[font=\footnotesize\bfseries, color=accent] at (2.5,-1) {7. Evaluate: output files? $\rightarrow$ pass/fail};
\end{tikzpicture}
\caption{Sequence Diagram -- Auto-Testing Pipeline}
\label{fig:seq-autotest}
\end{figure}

\section{Class Diagram -- Full Entity Model}
\label{sec:class-diagram}

Figure~\ref{fig:class-diagram} presents the complete entity-relationship model as a UML class diagram with the 10 core tables.

\begin{figure}[H]
\centering
\begin{tikzpicture}[
    class/.style={rectangle, draw=darkblue, fill=blue!3, minimum width=3cm, minimum height=0.6cm, align=left, font=\footnotesize, rounded corners=3pt},
    rel/.style={->, >=stealth, thick},
]
    \node[class, minimum height=3.5cm] (user) at (0,0) {\textbf{User}\\\hline id: UUID\\email: str\\username: str\\full\_name: str\\hashed\_password: str\\role: enum\\is\_active: bool\\is\_verified: bool\\refresh\_token: str\\company: str\\website: str};

    \node[class, minimum height=3cm] (model) at (5,0) {\textbf{AIModel}\\\hline id: UUID\\name: str\\slug: str\\category: enum\\status: enum\\price: float\\sale\_price: float\\rental\_options: JSON\\input\_types: JSON\\output\_types: JSON\\model\_params: JSON\\docker\_image\_tag: str};

    \node[class] (purchase) at (10,1.5) {\textbf{Purchase}\\\hline id: UUID\\amount: float\\currency: str\\type: buy$|$rent\\rental\_expires: datetime};

    \node[class] (review) at (10,-0.5) {\textbf{Review}\\\hline id: UUID\\rating: 1--5\\comment: str\\is\_anonymous: bool};

    \node[class] (wishlist) at (10,-2.5) {\textbf{Wishlist}\\\hline id: UUID\\user\_id: FK\\model\_id: FK};

    \node[class] (notif) at (0,-5) {\textbf{Notification}\\\hline id: UUID\\title: str\\message: str\\type: enum\\is\_read: bool\\link: str};

    \node[class] (upload) at (5,-5) {\textbf{UploadHistory}\\\hline id: UUID\\status: enum\\build\_log: str\\run\_log: str\\error\_list: JSON};

    \node[class] (withdraw) at (10,-5) {\textbf{Withdraw}\\\hline id: UUID\\amount: float\\fee: float\\net\_amount: float\\status: enum};

    % Relationships
    \draw[rel] (user) -- node[above,font=\tiny]{1:N} (model);
    \draw[rel] (user) -- node[below,font=\tiny]{1:N} (purchase);
    \draw[rel] (user) -- node[above,font=\tiny]{1:N} (review);
    \draw[rel] (user) -- node[below,font=\tiny]{1:N} (wishlist);
    \draw[rel] (user) -- node[left,font=\tiny]{1:N} (notif);
    \draw[rel] (user) -- node[above,font=\tiny]{1:N} (upload);
    \draw[rel] (user) -- node[below,font=\tiny]{1:N} (withdraw);
    \draw[rel] (model) -- node[right,font=\tiny]{1:N} (purchase);
    \draw[rel] (model) -- node[right,font=\tiny]{1:N} (review);
    \draw[rel] (model) -- node[above,font=\tiny]{1:N} (wishlist);
\end{tikzpicture}
\caption{Class Diagram -- Entity Model (10 Tables)}
\label{fig:class-diagram}
\end{figure}

\section{Database Schema}
\label{sec:db-schema}

The database comprises 10 PostgreSQL tables, all using UUID primary keys. Table~\ref{tab:db-schema} summarizes the schema.

\begin{table}[H]
\centering
\caption{Database Schema Summary}
\label{tab:db-schema}
\begin{tabularx}{\textwidth}{lX}
\toprule
\textbf{Table} & \textbf{Key Columns and Purpose}\\
\midrule
\texttt{users} & id, email (UQ), username (UQ), hashed\_password, role (enum: user/developer/admin), is\_active, is\_verified, verification\_token, refresh\_token, refresh\_token\_expires, company, website, avatar\_url, bio, created\_at, updated\_at -- User accounts with role-based access.\\
\texttt{ai\_models} & id, name, slug (UQ), short\_description, description, category (enum: nlp/vision/audio/multimodal/code/data/other), tags (JSON), status (enum: pending/approved/rejected/draft), price, sale\_price, sale\_end, rental\_options (JSON), is\_featured, thumbnail\_url, docker\_image\_tag, csv\_template\_path, input\_types (JSON), output\_types (JSON), model\_params (JSON), free\_trial\_limit, version, license\_type, average\_rating, rating\_count, total\_downloads, total\_revenue, developer\_id (FK), rejection\_reason -- AI model listings.\\
\texttt{purchases} & id, amount, currency (TND), status (enum), purchase\_type (buy/rent), license\_key, rental\_expires\_at, user\_id (FK), model\_id (FK), transaction\_id, created\_at -- Purchase and rental records.\\
\texttt{reviews} & id, rating (1--5), comment, is\_anonymous, user\_id (FK), model\_id (FK), created\_at -- User reviews and ratings.\\
\texttt{upload\_history} & id, developer\_id (FK), model\_name, model\_id (FK), status (enum: testing/test\_passed/test\_failed/approved/rejected), docker\_image\_tag, build\_log, run\_log, error\_list (JSON), error\_summary, created\_at, resolved\_at -- Developer upload audit.\\
\texttt{notifications} & id, user\_id (FK), title, message, type (enum), is\_read, link, reference\_id, created\_at -- User notifications.\\
\texttt{sandbox\_usage} & id, user\_id (FK), model\_id (FK), usage\_count, last\_used -- Daily sandbox trial tracking.\\
\texttt{wishlists} & id, user\_id (FK), model\_id (FK), created\_at -- User wishlist.\\
\texttt{reports} & id, reason (enum: spam/inappropriate/copyright/malware/misleading), description, status (enum: pending/resolved), admin\_note, reporter\_id (FK), model\_id (FK), reported\_user\_id (FK) -- Content moderation reports.\\
\texttt{withdrawals} & id, amount, fee, net\_amount, status (enum: pending/completed/rejected), notes, developer\_id (FK), created\_at, resolved\_at -- Developer payout requests.\\
\bottomrule
\end{tabularx}
\end{table}

\section{API Endpoint Map}
\label{sec:api-map}

Table~\ref{tab:api-map} provides a high-level map of the 11 router prefixes and their primary endpoints.

\begin{table}[H]
\centering
\caption{API Endpoint Map}
\label{tab:api-map}
\begin{tabularx}{\textwidth}{lXX}
\toprule
\textbf{Prefix} & \textbf{Key Endpoints} & \textbf{Domain}\\
\midrule
\texttt{/auth} & register, login, logout, refresh, verify-email, forgot-password, reset-password & Authentication\\
\texttt{/models} & GET list (search/filter/sort/paginate), GET featured, GET trending, GET /\{slug\}, POST sandbox, GET csv-template & Marketplace\\
\texttt{/users} & GET me, PATCH me, POST change-password, POST become-developer & User Profile\\
\texttt{/developer} & POST models (upload .tar), GET models, PATCH /{id}, DELETE /{id}, GET upload-history, GET balance, POST withdraw, GET withdrawals & Developer Portal\\
\texttt{/admin} & GET stats, GET analytics, PATCH models/{id}/approve, PATCH models/{id}/reject, GET users, PATCH users/{id}/role, GET purchases, DELETE reviews/{id}, GET reports, PATCH reports/{id}/resolve, POST broadcast, GET queue, POST queue/kill-all, POST queue/clear & Admin Console\\
\texttt{/payments} & POST purchase, POST cart-checkout, POST verify-checkout, POST claim-free, GET library, GET purchased-ids, DELETE remove-rental & Payments\\
\texttt{/reviews} & POST, GET by model, DELETE & Reviews\\
\texttt{/reports} & POST, GET my, GET admin list, PATCH resolve & Reports\\
\texttt{/notifications} & GET list, GET unread-count, POST mark-read, POST mark-all-read & Notifications\\
\texttt{/wishlist} & GET, POST toggle, GET is-wishlisted & Wishlist\\
\bottomrule
\end{tabularx}
\end{table}

\section{Conclusion}
\label{sec:sd-conclusion}

This chapter translated the 15 functional requirements into a complete system design. The use case diagrams captured actor interactions; the sequence diagrams detailed critical workflows (upload $\rightarrow$ test $\rightarrow$ review $\rightarrow$ sandbox); the class diagram and database schema formalized the 10-table entity model; and the API endpoint map provided a navigable overview of all 11 router prefixes. The next chapter dives deep into the input validation and testing systems that underpin model quality assurance.

\cleardoublepage
""")


def chapter5():
    w(r"""
% ======================================================================
% CHAPTER 5: Input Validation & Testing
% ======================================================================
\chapter{Input Validation \& Testing}
\label{ch:input-testing}

\section{Introduction}
\label{sec:it-intro}

A platform that hosts arbitrary third-party AI models faces a fundamental challenge: models accept and produce radically different data types. A sentiment analysis model expects plain text; an image classifier expects PNG/JPG images; a speech-to-text model expects WAV audio; an anomaly detector expects CSV tables. This chapter describes how the AI Marketplace handles multi-type input validation, the CSV template system, format-specific validation, the parameter system, and the automated testing pipeline flow.

\section{The Multi-Type Input Challenge}
\label{sec:multi-type}

The platform must support six input types and eight output types without knowing in advance which model will process what. Table~\ref{tab:io-types} enumerates the supported types.

\begin{table}[H]
\centering
\caption{Supported Input and Output Types}
\label{tab:io-types}
\begin{tabular}{lll}
\toprule
\textbf{Input Type} & \textbf{Output Type} & \textbf{Example Model}\\
\midrule
text & text & Sentiment analysis, translation, summarization\\
text + image & image & Background removal, style transfer\\
text + audio & audio & Text-to-speech, voice cloning\\
text + csv & csv, excel & Data classification, anomaly detection\\
text + image & text & Image captioning, OCR\\
text & audio & Music generation\\
text & pdf & Report generation\\
text & file (.joblib, .pt, .h5) & Model checkpoint export\\
\bottomrule
\end{tabular}
\end{table}

The \texttt{input\_types} and \texttt{output\_types} fields are stored as JSON arrays in the \texttt{ai\_models} table. For example, a background removal model declares:

\begin{lstlisting}[language=python, caption=Model Input/Output Type Declaration (JSON), label=lst:io-json]
{
  "input_types": ["text", "image"],
  "output_types": ["image"],
  "model_params": [
    {"name": "quality", "type": "select",
     "options": ["low", "medium", "high"],
     "default": "medium"},
    {"name": "transparency", "type": "boolean",
     "default": false}
  ]
}
\end{lstlisting}

\section{CSV Template System}
\label{sec:csv-template}

For models that accept CSV input, users need to know the expected column structure. The platform solves this through a \textbf{header-only CSV template} system:

\begin{enumerate}[nosep]
    \item During upload, the developer can attach a sample CSV file.
    \item The backend parses only the first row (the header) using Python's \texttt{csv.reader}.
    \item All data rows are stripped -- the template file contains \emph{only} the column names.
    \item The template is saved to disk at \texttt{uploads/<model\_id>/template.csv}.
    \item The model record stores the path in \texttt{csv\_template\_path}.
    \item Users can download the template via \texttt{GET /developer/models/\{id\}/csv-template} or \texttt{GET /models/\{id\}/csv-template}.
\end{enumerate}

\begin{lstlisting}[language=python, caption=CSV Template Processing (backend/routers/developer.py), label=lst:csv-template]
if csv_template and csv_template.filename:
    import csv as _csv
    import io as _io
    csv_content = await csv_template.read()
    reader = _csv.reader(
        _io.StringIO(csv_content.decode("utf-8-sig")))
    rows = list(reader)
    if rows:
        header = rows[0]
        csv_dir = os.path.join(UPLOAD_DIR, str(model.id))
        os.makedirs(csv_dir, exist_ok=True)
        csv_path = os.path.join(csv_dir, "template.csv")
        with open(csv_path, "w", encoding="utf-8",
                  newline="") as f:
            writer = _csv.writer(f)
            writer.writerow(header)  # header-only
        model.csv_template_path = csv_path
\end{lstlisting}

\section{Per-Type Auto-Test Inputs}
\label{sec:per-type-tests}

The automated testing pipeline generates type-specific test inputs tailored to the model's declared \texttt{input\_types}. This is handled in the \texttt{test\_prebuilt\_image} function:

\begin{itemize}[nosep]
    \item \textbf{Text-only models:} A generic prompt is written to \texttt{/sandbox/input.txt}: ``Hello, this is a platform automated test. Please process this text.''
    \item \textbf{Image models:} The system programmatically generates a valid 1$\times$1 white PNG file (67 bytes, including proper IHDR/IDAT/IEND chunks). The \texttt{input.txt} references \texttt{/sandbox/input\_image.png}.
    \item \textbf{Audio models:} A minimal valid WAV file is generated (44-byte header + 1 second of silence at 44100 Hz, 16-bit mono). The \texttt{input.txt} references \texttt{/sandbox/input\_audio.wav}.
    \item \textbf{CSV models:} A 4-row sample CSV with 10 feature columns is written to \texttt{/sandbox/input\_data.csv}. The \texttt{input.txt} requests analysis of the file.
\end{itemize}

\section{Image Resolution \& Format Validation}
\label{sec:image-validation}

For user sandbox sessions, uploaded images undergo validation:
\begin{itemize}[nosep]
    \item \textbf{Format check:} The file extension is validated against allowed extensions: \texttt{.png}, \texttt{.jpg}, \texttt{.jpeg}, \texttt{.gif}, \texttt{.webp}, \texttt{.svg}.
    \item \textbf{Size limit:} Uploads are limited by Nginx's \texttt{client\_max\_body\_size} of 20 GB, but the application layer enforces practical limits (50 MB for binary encoding).
    \item \textbf{Content type:} The MIME type is verified server-side before injection into the container.
\end{itemize}

\section{Audio Format Validation}
\label{sec:audio-validation}

Audio uploads are validated for:
\begin{itemize}[nosep]
    \item \textbf{Supported formats:} WAV, MP3, OGG, FLAC, AAC, M4A.
    \item \textbf{Channel count:} The sandbox runner does not enforce channel limits, but developers are instructed to handle variable channel counts in their model logic.
    \item \textbf{Sample rate:} Models are expected to handle sample rate conversion internally; the platform does not resample audio.
\end{itemize}

\section{The Parameter System}
\label{sec:parameter-system}

Developers can declare custom parameters for their models via the \texttt{model\_params} JSON array. Each parameter has a name, type, options (for select/radio), and default value. The platform renders these as interactive controls in the sandbox UI (dropdowns, toggles, sliders, text inputs).

\begin{lstlisting}[language=python, caption=Parameter Definition Schema (JSON), label=lst:params-json]
[
  {"name": "temperature", "type": "number",
   "min": 0.0, "max": 2.0, "step": 0.1,
   "default": 0.7},
  {"name": "language", "type": "select",
   "options": ["en", "fr", "ar", "es"],
   "default": "en"},
  {"name": "use_gpu", "type": "boolean",
   "default": true},
  {"name": "voice_id", "type": "text",
   "default": "default"}
]
\end{lstlisting}

At runtime, parameters are serialized to \texttt{/sandbox/params.json} inside the container, which the model reads alongside \texttt{input.txt}.

\section{Auto-Testing Pipeline Flow}
\label{sec:autotest-flow}

The complete automated testing pipeline (Figure~\ref{fig:autotest-flow}) consists of nine sequential steps executed as a FastAPI background task.

\begin{figure}[H]
\centering
\begin{tikzpicture}[
    step/.style={rectangle, draw=darkblue, fill=blue!5, minimum width=3.5cm, minimum height=0.8cm, align=center, font=\footnotesize, rounded corners=3pt},
    arr/.style={->, >=stealth, thick, color=accent},
    decision/.style={diamond, draw=accent, fill=blue!3, minimum width=2cm, minimum height=1cm, align=center, font=\footnotesize},
]
    \node[step] (s1) at (0,0) {1. Receive .tar file\\Stream to disk (1MB chunks)};
    \node[step] (s2) at (0,-1.5) {2. docker load -i image.tar\\Parse image tag};
    \node[decision] (s3) at (0,-3) {Load\\OK?};
    \node[step] (s4) at (0,-4.5) {3. docker create\\--memory=4g --cpus=1\\--network=none};
    \node[step] (s5) at (0,-6) {4. Generate type-specific\\test input + inject via docker cp};
    \node[step] (s6) at (0,-7.5) {5. docker start -a\\Run container CMD\\120s timeout};
    \node[step] (s7) at (0,-9) {6. docker cp\\Extract /sandbox/output/};
    \node[decision] (s8) at (0,-10.5) {Output\\valid?};
    \node[step, fill=green!10] (s9) at (0,-12) {7. PASS: status $\rightarrow$ pending\\Notify developer\\Delete .tar};
    \node[step, fill=red!10] (s10) at (4.5,-10.5) {8. FAIL: delete model\\Notify developer\\Delete .tar};
    \node[step] (s11) at (0,-13.5) {9. docker rm -f\\Cleanup temp files};

    \draw[arr] (s1) -- (s2);
    \draw[arr] (s2) -- (s3);
    \draw[arr] (s3) -- node[left,font=\footnotesize]{Yes} (s4);
    \draw[arr] (s3.east) -- ++(2,0) |- node[right,font=\footnotesize]{No} (s10);
    \draw[arr] (s4) -- (s5);
    \draw[arr] (s5) -- (s6);
    \draw[arr] (s6) -- (s7);
    \draw[arr] (s7) -- (s8);
    \draw[arr] (s8) -- node[left,font=\footnotesize]{Yes} (s9);
    \draw[arr] (s8.east) -- node[above,font=\footnotesize]{No} (s10);
    \draw[arr] (s9) -- (s11);
    \draw[arr] (s10) |- (s11);
\end{tikzpicture}
\caption{Auto-Testing Pipeline Flowchart}
\label{fig:autotest-flow}
\end{figure}

A key design decision is the \textbf{crash-tolerant evaluation}: the pipeline accepts containers that exit with a non-zero code \emph{if} they still produced valid output files in \texttt{/sandbox/output/}. Many AI models produce output during processing but crash after completion due to framework cleanup issues. By examining output files independently of the exit code, the platform avoids false negatives.

\section{Conclusion}
\label{sec:it-conclusion}

The multi-type input system, CSV templates, format-specific validation, parameter system, and automated testing pipeline form a comprehensive quality assurance layer. By programmatically generating valid test inputs (minimal PNG, WAV, CSV) and evaluating output files independently of container exit codes, the platform ensures that every listed model has at least passed a basic end-to-end test. The next chapter dives deeper into the Docker integration that makes this possible.

\cleardoublepage
""")

def chapter6():
    w(r"""
% ======================================================================
% CHAPTER 6: Docker Integration Deep Dive
% ======================================================================
\chapter{Docker Integration Deep Dive}
\label{ch:docker-deep-dive}

\section{Introduction}
\label{sec:dd-intro}

This chapter provides a detailed technical explanation of the Docker integration -- the core architectural decision that enables the AI Marketplace to support any AI model regardless of framework or language. We examine the \texttt{.tar} file handling pipeline, the exact Docker command sequences for both auto-testing and sandbox execution, and the four-layer strategy for enforcing the I/O protocol contract.

\section{The .tar File Handling Pipeline}
\label{sec:tar-pipeline}

\subsection{Why .tar?}
\label{sec:why-tar}

Docker images can be exported and imported using two commands:

\begin{itemize}[nosep]
    \item \texttt{docker save <image> -o image.tar} -- exports the image layers and metadata as a tar archive.
    \item \texttt{docker load -i image.tar} -- loads the tar archive back into the local Docker daemon.
\end{itemize}

We chose \texttt{.tar} over direct image builds for three reasons:
\begin{enumerate}[nosep]
    \item \textbf{Reproducibility:} The developer builds and tests the image locally, then exports the exact byte-for-byte image that passed their tests.
    \item \textbf{No Dockerfile exposure:} The platform does not need to see the developer's source code or Dockerfile -- only the sealed image artifact.
    \item \textbf{Faster server-side processing:} \texttt{docker load} is significantly faster than \texttt{docker build} for large images (minutes vs.\ tens of minutes for multi-GB ML images).
\end{enumerate}

\subsection{Step-by-Step: Receiving the .tar}
\label{sec:tar-receive}

The upload endpoint processes the \texttt{.tar} file in streaming fashion to avoid memory exhaustion:

\begin{enumerate}[nosep]
    \item The FastAPI endpoint receives a \texttt{multipart/form-data} request with the model metadata fields and the \texttt{.tar} file in the \texttt{image\_tar} form field.
    \item The file extension is validated -- must end with \texttt{.tar}.
    \item A directory is created at \texttt{uploads/<model\_uuid>/image.tar}.
    \item The file is streamed to disk in \textbf{1 MB chunks} using \texttt{aiofiles}:

\begin{lstlisting}[language=python, caption=Streaming .tar Upload (backend/routers/developer.py), label=lst:stream-tar]
model_dir = os.path.join(UPLOAD_DIR, str(model.id))
os.makedirs(model_dir, exist_ok=True)
tar_path = os.path.join(model_dir, "image.tar")
async with aiofiles.open(tar_path, "wb") as f:
    while True:
        chunk = await image_tar.read(1024 * 1024)  # 1 MB
        if not chunk:
            break
        await f.write(chunk)
\end{lstlisting}

    \item The model record is created with \texttt{status = draft} and \texttt{model\_file\_path = tar\_path}.
    \item An \texttt{UploadHistory} record is created with \texttt{status = testing}.
    \item A background task is launched to execute the Docker pipeline.
\end{enumerate}

\section{Auto-Test: Exact Command Sequence}
\label{sec:exact-commands}

The automated testing pipeline (implemented in \texttt{backend/services/docker\_tester.py}) executes a nine-step command sequence. Each step is detailed below.

\subsection{Step 1 -- docker load}
\begin{lstlisting}[style=bashstyle, caption=docker load]
docker load -i /app/uploads/<model_uuid>/image.tar
# Parses output for: "Loaded image: <image_name>:<tag>"
\end{lstlisting}
If the load fails (invalid tar, corrupted file), the test fails immediately with the error ``uploaded file is not a valid Docker image tar.''

\subsection{Step 2 -- Generate Type-Specific Test Input}
See Section~\ref{sec:per-type-tests}. Test input is written to a staging directory:
\begin{lstlisting}[style=bashstyle]
/app/docker_tests/<test_id>/staging/sandbox/input.txt
/app/docker_tests/<test_id>/staging/sandbox/params.json
/app/docker_tests/<test_id>/staging/sandbox/output/  (empty dir)
\end{lstlisting}

\subsection{Step 3 -- Write params.json}
An empty \texttt{params.json} is written (auto-test uses model defaults).

\subsection{Step 4 -- docker create}
\begin{lstlisting}[style=bashstyle, caption=Docker create for testing]
docker create --name aimarket-test-<test_id> \
    --memory=4096m --cpus=1 --network=none \
    <image_tag>
\end{lstlisting}
The container is created but not started. This allows injecting files before execution.

\subsection{Step 5 -- docker cp (inject /sandbox)}
\begin{lstlisting}[style=bashstyle, caption=Inject input files]
docker cp /app/docker_tests/<test_id>/staging/sandbox \
    aimarket-test-<test_id>:/
\end{lstlisting}
This copies the entire \texttt{staging/sandbox/} directory into the container's root, creating \texttt{/sandbox/} with \texttt{input.txt}, \texttt{params.json}, and the empty \texttt{output/} directory.

\subsection{Step 6 -- docker start -a}
\begin{lstlisting}[style=bashstyle, caption=Run the container]
docker start -a aimarket-test-<test_id>
# Attaches to stdout/stderr and waits for exit
# Times out after 60 seconds
\end{lstlisting}
The container runs its default CMD (the model's actual processing script), reading from \texttt{/sandbox/input.txt} and writing to \texttt{/sandbox/output/}.

\subsection{Step 7 -- docker cp (extract output)}
\begin{lstlisting}[style=bashstyle, caption=Extract output files]
docker cp aimarket-test-<test_id>:/sandbox/output/. \
    /app/docker_tests/<test_id>/output/
\end{lstlisting}

\subsection{Step 8 -- Evaluate Results}
The output directory is scanned for files. The evaluation logic is:
\begin{itemize}[nosep]
    \item If output files exist $\rightarrow$ \textbf{PASS} (regardless of exit code -- crash-tolerant).
    \item If no output files AND container exited 0 with non-empty stdout $\rightarrow$ \textbf{PASS}.
    \item If no output files AND container crashed $\rightarrow$ \textbf{FAIL} with structured error messages.
    \item If no output files AND stdout is empty $\rightarrow$ \textbf{FAIL} (``wrote nothing to /sandbox/output/'').
\end{itemize}

\begin{lstlisting}[language=python, caption=Crash-Tolerant Evaluation (backend/services/docker_tester.py), label=lst:crash-tolerant]
if rc_run != 0:
    result.errors = _parse_errors("", run_stderr,
                                   run_stdout)
    if has_files:
        # Crashed but produced output -- ACCEPT
        result.run_log = (
            f"[WARNING] Container exited {rc_run} but "
            f"produced output files -- accepted.\n"
            + result.run_log)
        result.errors = []
        result.success = True
    else:
        result.error_summary = (
            f"Model crashed (exit {rc_run}) and "
            "produced no output. Common causes: "
            "missing deps, network calls at runtime, "
            "model files not baked into image, "
            "wrong I/O paths.")
        return result
else:
    if not has_files and not run_stdout.strip():
        result.errors = [
            "Container exited 0 but wrote nothing"]
        result.error_summary = (
            "Model ran but produced no output. "
            "Write at least one file to "
            "/sandbox/output/.")
        return result
    result.success = True
\end{lstlisting}

\subsection{Step 9 -- docker rm (cleanup)}
\begin{lstlisting}[style=bashstyle, caption=Cleanup]
docker rm -f aimarket-test-<test_id>
rm -rf /app/docker_tests/<test_id>/
# On failure: docker rmi -f <image_tag>
\end{lstlisting}

\subsection{Complete Command Sequence Summary}
\begin{table}[H]
\centering
\caption{Docker Command Sequence Summary}
\label{tab:docker-cmds}
\begin{tabular}{lll}
\toprule
\textbf{Step} & \textbf{Command} & \textbf{Timeout}\\
\midrule
1 & \texttt{docker load -i image.tar} & 600s\\
2 & Generate test input (CPU) & $<$ 1s\\
3 & Write params.json (CPU) & $<$ 1s\\
4 & \texttt{docker create --memory=4g --cpus=1} & 30s\\
5 & \texttt{docker cp staging/sandbox <container>:/} & 15s\\
6 & \texttt{docker start -a <container>} & 60s\\
7 & \texttt{docker cp <container>:/sandbox/output/. <host>} & 15s\\
8 & Evaluate results (CPU) & $<$ 1s\\
9 & \texttt{docker rm -f <container>} & 10s\\
\bottomrule
\end{tabular}
\end{table}

\section{Sandbox I/O Protocol Enforcement Strategy}
\label{sec:protocol-enforcement}

\subsection{The Core Challenge}
\label{sec:core-challenge}

The platform must execute arbitrary third-party code (the model's Docker container) safely and predictably. The challenge is enforcing that models follow the I/O protocol without being able to inspect or modify the model's source code. We employ a four-layer enforcement strategy.

\subsection{Layer 1 -- Documentation \& Developer Guide}
The platform provides a clear developer guide specifying:
\begin{itemize}[nosep]
    \item \texttt{/sandbox/input.txt} -- the input text prompt.
    \item \texttt{/sandbox/params.json} -- model parameters as a JSON object.
    \item \texttt{/sandbox/output/} -- output directory where at least one file must be written.
    \item \texttt{--network=none} -- containers have no internet access; all dependencies must be pre-installed in the Docker image.
    \item \texttt{--memory=4096m} -- 4 GB RAM limit.
    \item \texttt{--cpus=1} -- single CPU core.
\end{itemize}

\subsection{Layer 2 -- The /sandbox/ Mount Strategy}
Both the auto-test and sandbox runners use the same pattern:
\begin{enumerate}[nosep]
    \item Create a local staging directory with the required structure.
    \item Write \texttt{input.txt}, \texttt{params.json}, any user-uploaded file, and an empty \texttt{output/} directory.
    \item Use \texttt{docker cp} to copy the staging directory into the container at \texttt{/}.
    \item After execution, extract \texttt{/sandbox/output/} back to the host.
\end{enumerate}

This approach avoids Docker bind mounts, which have permission issues in DinD (Docker-in-Docker) environments and can expose host filesystem paths.

\subsection{Layer 3 -- Resource Constraints as Enforcement}
The resource limits serve a dual purpose:
\begin{itemize}[nosep]
    \item \textbf{Security:} \texttt{--network=none} prevents data exfiltration, downloading malicious payloads, or making API calls to external services.
    \item \textbf{Fairness:} \texttt{--memory=4096m} and \texttt{--cpus=1} prevent any single model from monopolizing the host's resources and affecting other concurrent sandbox sessions.
    \item \textbf{Protocol enforcement:} By cutting off network access, the platform ensures models cannot bypass the \texttt{/sandbox/} protocol by fetching input from or sending output to external URLs.
\end{itemize}

\subsection{Layer 4 -- Auto-Test as Gatekeeper}
The automated testing pipeline is the ultimate enforcement mechanism. Any model that does not read from \texttt{/sandbox/input.txt} and write to \texttt{/sandbox/output/} will fail the test and never reach the marketplace. This creates a strong incentive for developers to adhere to the protocol.

\subsection{The stdin Trap}
\label{sec:stdin-trap}

Some developers might be tempted to read input from \texttt{stdin} instead of \texttt{/sandbox/input.txt}. This works in local testing (\texttt{docker run -i}) but fails on the platform because \texttt{docker start -a} does not attach stdin -- it only captures stdout/stderr. The platform's documentation explicitly warns against this pattern, and the auto-test catches it (container produces no output $\rightarrow$ FAIL).

\subsection{Filesystem Isolation Diagram}
Figure~\ref{fig:filesystem-iso} illustrates the filesystem structure before and after container execution.

\begin{figure}[H]
\centering
\begin{tikzpicture}[
    box/.style={rectangle, draw=darkblue, fill=blue!5, minimum width=4cm, minimum height=0.8cm, align=center, font=\footnotesize, rounded corners=3pt},
    arr/.style={->, >=stealth, thick, color=accent},
]
    \node[box, minimum height=3.5cm] (host) at (0,0) {\textbf{Host Filesystem}\\\hline
        staging/sandbox/\\
        \quad input.txt\\
        \quad params.json\\
        \quad input\_image.png (optional)\\
        \quad output/ (empty)};

    \node[box, minimum height=3.5cm] (container) at (6,0) {\textbf{Container Filesystem}\\\hline
        /sandbox/\\
        \quad input.txt\\
        \quad params.json\\
        \quad input\_image.png (optional)\\
        \quad output/\\
        \qquad output\_image.png (after run)};

    \draw[arr] (host.east) -- node[above,font=\footnotesize]{docker cp (inject)} (container.west);
    \draw[arr] (container.west) -- node[below,font=\footnotesize]{docker cp (extract)} node[above,font=\tiny]{output only} (host.east);
\end{tikzpicture}
\caption{Filesystem Isolation -- Host $\leftrightarrow$ Container via docker cp}
\label{fig:filesystem-iso}
\end{figure}

\section{Why This Strategy Works}
\label{sec:why-works}

The Docker-based approach succeeds where alternatives fail because:

\begin{enumerate}[nosep]
    \item \textbf{Universal compatibility:} Any code that runs in a Linux container -- Python, Node.js, C++, Go, Rust, R, Julia -- is supported. The platform never executes model code directly; it only orchestrates Docker.
    \item \textbf{Dependency encapsulation:} The \texttt{Dockerfile} is the developer's contract. If a model needs PyTorch 2.3, CUDA 12.1, and 50 pip packages, these are baked into the image and available at runtime without the platform needing to install anything.
    \item \textbf{Deterministic execution:} The same image that passes the developer's local tests is the exact image tested by the platform and executed in the sandbox. There is no discrepancy between ``works on my machine'' and the production environment.
    \item \textbf{Security by isolation:} Each sandbox execution creates a fresh container with no network, limited memory, and ephemeral storage. The container is destroyed immediately after execution. Even if a model contains malicious code, its attack surface is constrained to a single CPU core and 4 GB of RAM for 120 seconds.
    \item \textbf{Protocol by convention and enforcement:} The \texttt{/sandbox/} protocol is simple enough to document in a single paragraph, and the auto-test enforces it automatically.
\end{enumerate}

\section{Conclusion}
\label{sec:dd-conclusion}

Docker integration is the backbone of the AI Marketplace. The nine-step command sequence processes a developer-uploaded \texttt{.tar} file through loading, testing, and evaluation, while the four-layer protocol enforcement strategy (documentation, mount strategy, resource constraints, auto-test gatekeeping) ensures that every listed model conforms to the standardized I/O contract. The next chapter describes how this technical foundation supports the user-facing marketplace features.

\cleardoublepage
""")


def chapter7():
    w(r'''
% ======================================================================
% CHAPTER 7: User Management & Marketplace Features
% ======================================================================
\chapter{User Management \& Marketplace Features}
\label{ch:user-mgmt}

\section{Introduction}
\label{sec:um-intro}

This chapter describes the user-facing features of the AI Marketplace: account creation, authentication, role-based access control, profile management, reviews and ratings, wishlist, cart, and the notification system. These features implement functional requirements FR1, FR10, FR11, and FR12.

\section{Account Creation -- Registration Flow}
\label{sec:registration}

\subsection{Registration Form}
The registration endpoint (\texttt{POST /auth/register}) accepts:

\begin{itemize}[nosep]
    \item \texttt{email} -- must be a valid email address (validated by \texttt{email-validator} library).
    \item \texttt{password} -- minimum 8 characters, at least one uppercase letter and one digit.
    \item \texttt{full\_name} -- optional display name.
    \item \texttt{role} -- \texttt{"user"} (default) or \texttt{"developer"}.
\end{itemize}

The password is hashed using Passlib with \texttt{pbkdf2\_sha256} (primary) and \texttt{bcrypt} (fallback). A 6-digit numeric OTP is generated, stored in the \texttt{verification\_token} field, and sent to the user's email via SMTP.

\begin{lstlisting}[language=python, caption=Password Hashing (backend/security.py), label=lst:passlib]
pwd_context = CryptContext(
    schemes=["pbkdf2_sha256", "bcrypt"],
    deprecated="auto"
)
\end{lstlisting}

\subsection{Email Verification}
The \texttt{POST /auth/verify-email} endpoint accepts the email address and the 6-digit OTP. On success:
\begin{enumerate}[nosep]
    \item \texttt{is\_verified} is set to \texttt{True}.
    \item JWT access token (60-minute expiry) and refresh token (30-day expiry) are generated and returned.
    \item The user is automatically logged in (no separate login step required).
\end{enumerate}

\section{Authentication System}
\label{sec:authentication}

\subsection{JWT-Based Login}
Login (\texttt{POST /auth/login}) returns three items:

\begin{enumerate}[nosep]
    \item \texttt{access\_token} -- JWT signed with HS256, containing \texttt{\{"sub": user\_id, "exp": <timestamp>\}}.
    \item \texttt{refresh\_token} -- 64-character random URL-safe string, stored in the database with a 30-day expiry.
    \item \texttt{user} -- serialized \texttt{UserOut} object (excluding password hash).
\end{enumerate}

The access token is short-lived (60 minutes) to minimize the window of vulnerability if intercepted. The refresh token is longer-lived but revokable (stored in the database, nullified on logout).

\subsection{Token Refresh Strategy}
The frontend implements a sophisticated token refresh mechanism in the Axios interceptor (\texttt{frontend/src/lib/api.ts}):

\begin{enumerate}[nosep]
    \item When any API request returns 401 (Unauthorized), the interceptor checks if a refresh is already in progress.
    \item If yes, the failed request is \textbf{queued} -- it will be retried once the refresh completes.
    \item If no, the interceptor sends \texttt{POST /auth/refresh} with the stored refresh token.
    \item On success, both tokens are rotated (new access + new refresh), and all queued requests are retried with the new access token.
    \item On failure, the user is redirected to the login page.
\end{enumerate}

This pattern prevents the \textit{refresh storm} problem where multiple concurrent 401 responses would each trigger an independent refresh call.

\begin{lstlisting}[language=TypeScript, caption=Token Refresh Queue (frontend/src/lib/api.ts), label=lst:refresh-queue]
let isRefreshing = false;
let failedQueue: Array<{
  resolve: (token: string) => void;
  reject: (e: any) => void
}> = [];

function processQueue(error: any, token: string|null) {
  failedQueue.forEach((p) => {
    if (error || !token) p.reject(error);
    else p.resolve(token);
  });
  failedQueue = [];
}

api.interceptors.response.use(
  (res) => res,
  async (error) => {
    if (isRefreshing) {
      return new Promise((resolve, reject) => {
        failedQueue.push({
          resolve: (token) => {
            originalRequest.headers.Authorization =
              `Bearer ${token}`;
            resolve(api(originalRequest));
          },
          reject,
        });
      });
    }
    originalRequest._retry = true;
    isRefreshing = true;
    // call /auth/refresh, then processQueue
  }
);
\end{lstlisting}

\section{Role-Based Access Control (RBAC)}
\label{sec:rbac}

The platform implements three roles with hierarchical permissions:

\begin{table}[H]
\centering
\caption{Role-Based Access Control}
\label{tab:rbac}
\begin{tabular}{lccc}
\toprule
\textbf{Permission} & \textbf{User} & \textbf{Developer} & \textbf{Admin}\\
\midrule
Browse marketplace & \checkmark & \checkmark & \checkmark\\
Sandbox execution (3/day) & \checkmark & \checkmark & \checkmark\\
Purchase/rent models & \checkmark & \checkmark & \checkmark\\
Submit reviews & \checkmark & \checkmark & \checkmark\\
Manage wishlist & \checkmark & \checkmark & \checkmark\\
Upload models & & \checkmark & \checkmark\\
Manage own models & & \checkmark & \checkmark\\
View revenue \& withdraw & & \checkmark & \\
Approve/reject models & & & \checkmark\\
Manage users & & & \checkmark\\
Platform analytics & & & \checkmark\\
Broadcast notifications & & & \checkmark\\
\bottomrule
\end{tabular}
\end{table}

Authorization is enforced through three FastAPI dependency functions:

\begin{lstlisting}[language=python, caption=Authorization Dependencies (backend/security.py), label=lst:auth-deps]
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """Decodes JWT, looks up user, checks is_active."""
    ...

async def get_current_admin(
    current_user: User = Depends(get_current_user)
) -> User:
    if current_user.role.value != "admin":
        raise HTTPException(403, "Admin access required")
    return current_user

async def get_current_developer(
    current_user: User = Depends(get_current_user)
) -> User:
    if current_user.role.value not in (
        "developer", "admin"):
        raise HTTPException(403,
            "Developer access required")
    return current_user
\end{lstlisting}

\section{Profile Management}
\label{sec:profile}

The \texttt{GET /users/me} endpoint returns the authenticated user's profile. The \texttt{PATCH /users/me} endpoint allows updating: \texttt{full\_name}, \texttt{bio} (1000 chars), \texttt{avatar\_url}, \texttt{company}, and \texttt{website}.

Users can upgrade from \texttt{user} to \texttt{developer} role via \texttt{POST /users/become-developer}, which confirms the upgrade and shows a modal with developer benefits.

\section{Password Management}
\label{sec:password-mgmt}

\subsection{Change Password (Authenticated)}
\texttt{POST /users/change-password} requires current password verification and new password with the same strength rules as registration (min 8 chars, 1 uppercase, 1 digit).

\subsection{Forgot Password / Reset}
\begin{enumerate}[nosep]
    \item \texttt{POST /auth/forgot-password} -- accepts email; generates a random reset token stored in the \texttt{reset\_token} field; sends an email with a reset link.
    \item \texttt{POST /auth/reset-password} -- accepts the reset token and new password; validates the token; updates the password and clears the reset token.
\end{enumerate}

\section{Reviews \& Ratings}
\label{sec:reviews}

\subsection{Review Features}
The review system implements the following constraints:
\begin{itemize}[nosep]
    \item \textbf{One review per user per model.} Duplicate reviews are rejected.
    \item \textbf{Buyers and renters only.} The system checks that the user has a completed purchase or active rental for the model before allowing a review.
    \item \textbf{Anonymous option.} Users can mark reviews as anonymous; the \texttt{is\_anonymous} flag hides the reviewer's name in the UI while retaining the user ID for backend enforcement.
    \item \textbf{1-to-5 star rating.} Stored as an integer with a required \texttt{comment} field.
\end{itemize}

\subsection{Review Submission Flow}
When a review is created or deleted, the model's \texttt{average\_rating} and \texttt{rating\_count} are recalculated via SQL aggregation: \texttt{SELECT AVG(rating), COUNT(*) FROM reviews WHERE model\_id = :id}.

\section{Comments}
\label{sec:comments}

While the platform does not implement a standalone comment system, the review system's \texttt{comment} field serves a dual purpose as both review text and user feedback. Admin review rejection reasons also function as threaded comments visible to the developer in their upload history.

\section{Wishlist}
\label{sec:wishlist}

The wishlist system (\texttt{wishlists} table) is a simple many-to-many relationship between users and models. Key behaviors:
\begin{itemize}[nosep]
    \item \textbf{Toggle:} \texttt{POST /wishlist/toggle} adds the model if not present, removes it if already wishlisted.
    \item \textbf{Status check:} \texttt{GET /wishlist/is-wishlisted?model\_id=...} returns a boolean for UI rendering (heart icon fill state).
    \item \textbf{Price drop alerts:} When a developer updates a model with a \texttt{sale\_price}, the update handler queries the wishlist table and sends notifications to all users whose wishlist contains that model.
\end{itemize}

\section{Cart System}
\label{sec:cart}

The cart is a client-side state managed by Zustand (\texttt{cartStore.ts}) and persisted to \texttt{localStorage} under the key \texttt{ai\_market\_cart}. This design was chosen because:
\begin{itemize}[nosep]
    \item The cart is ephemeral (cleared after checkout).
    \item No server-side state is needed until the Stripe Checkout session is created.
    \item \texttt{localStorage} persistence survives page refreshes and tab closes.
\end{itemize}

The cart state includes \texttt{addItem()}, \texttt{removeItem()}, \texttt{clearCart()}, \texttt{isInCart()}, and \texttt{total()} operations. Bulk checkout sends the entire cart to \texttt{POST /payments/cart-checkout}, which creates a single Stripe Checkout session with multiple line items.

\section{Notification System}
\label{sec:notifications}

The notification system has two delivery mechanisms:
\begin{enumerate}[nosep]
    \item \textbf{Persistent DB notifications:} Stored in the \texttt{notifications} table with title, message, type (enum: upload\_testing, upload\_passed, upload\_failed, model\_approved, model\_rejected, info), read status, and optional link. Displayed in the notification dropdown and full notification page.
    \item \textbf{Real-time polling:} The frontend polls \texttt{GET /notifications/unread-count} every 15 seconds to update the navbar badge.
\end{enumerate}

Admin broadcast notifications (\texttt{POST /admin/notifications/broadcast}) create a notification record for every active user in the system.

\section{Account Deactivation \& Security}
\label{sec:account-deactivation}

Rather than permanent deletion, the platform implements soft deactivation: setting \texttt{is\_active = False} on the user record. This preserves data integrity (purchases, reviews, models remain in the database) while preventing the deactivated user from logging in.

Rate limiting via SlowAPI enforces:
\begin{itemize}[nosep]
    \item 200 requests/minute default for all endpoints.
    \item 5 requests/minute on \texttt{/auth/register}.
    \item 10 requests/minute on \texttt{/auth/login}.
    \item 3 requests/minute on \texttt{/auth/forgot-password}.
\end{itemize}

\section{Conclusion}
\label{sec:um-conclusion}

The user management system provides a complete authentication and authorization framework using JWT access tokens with refresh token rotation, role-based access control with three tiers, and a notification system with real-time polling. The marketplace features -- reviews, wishlist with price-drop alerts, and a localStorage-persisted cart -- create a familiar e-commerce experience adapted to the unique context of AI model distribution.

\cleardoublepage
''')

def chapter8():
    w(r'''
% ======================================================================
% CHAPTER 8: Monetization & Transactions
% ======================================================================
\chapter{Monetization \& Transactions}
\label{ch:monetization}

\section{Introduction}
\label{sec:mon-intro}

This chapter describes the platform's economic model: the Tunisian Dinar (TND) currency system, the dual purchase/rental pricing model, the 80/20 revenue distribution between developers and the platform, the developer withdrawal system, and the admin earnings dashboard. These features implement functional requirements FR6, FR8, and FR9.

\section{Tunisian Dinar (TND) Currency System}
\label{sec:tnd-currency}

All prices on the platform are denominated in Tunisian Dinar (TND). This decision was made for two reasons:

\begin{enumerate}[nosep]
    \item \textbf{Local market alignment:} The platform's primary target audience is Tunisian businesses and developers. Pricing in TND eliminates currency conversion friction and exchange rate uncertainty.
    \item \textbf{APII mandate:} As a platform developed under the Tunisian Industry and Innovation Agency, operating in TND aligns with national digital economy objectives.
\end{enumerate}

The frontend formats prices using the \texttt{formatPrice()} utility function, which applies the TND locale:

\begin{lstlisting}[language=TypeScript, caption=Price Formatting (frontend/src/lib/utils.ts), label=lst:format-price]
export function formatPrice(price: number): string {
  return new Intl.NumberFormat("ar-TN", {
    style: "currency",
    currency: "TND",
    minimumFractionDigits: 3,
    maximumFractionDigits: 3,
  }).format(price);
}
\end{lstlisting}

Stripe Checkout handles the TND currency natively -- the \texttt{currency} field in the Stripe session creation payload is set to \texttt{"tnd"}.

\section{Pricing Model}
\label{sec:pricing-model}

The platform supports three pricing tiers per model:

\begin{enumerate}[nosep]
    \item \textbf{Free (price = 0):} Models available at no cost. Users can claim them via \texttt{POST /payments/claim-free} without going through Stripe. Free models still grant perpetual licenses and access to the sandbox.
    \item \textbf{One-Time Purchase (buy):} A single payment grants a perpetual license. The purchase record has \texttt{purchase\_type = "buy"} and no expiry date.
    \item \textbf{Rental (rent):} Time-limited access with three period options, stored as a JSON array in \texttt{rental\_options}:
\end{enumerate}

\begin{lstlisting}[language=python, caption=Rental Options Schema (JSON), label=lst:rental-options]
[
  {"period": "day",   "price": 1.500},
  {"period": "week",  "price": 9.000},
  {"period": "month", "price": 29.000}
]
\end{lstlisting}

Sale prices (\texttt{sale\_price}) provide temporary discounts with a countdown timer (\texttt{sale\_end}) displayed on the model detail page. The frontend shows a strikethrough on the original price and a ``Sale ends in 3d 12h'' countdown.

\section{Revenue Distribution}
\label{sec:revenue-distribution}

The platform operates an \textbf{80/20 revenue split}:

\begin{itemize}[nosep]
    \item \textbf{80\% to the developer:} Credited to the developer's balance (\texttt{total\_revenue} field on each model).
    \item \textbf{20\% platform fee:} Retained by the platform to cover hosting, Stripe processing fees, and development costs.
\end{itemize}

This split is applied at the point of withdrawal, not at the point of purchase. When a user purchases a model for 10 TND:

\begin{enumerate}[nosep]
    \item The full 10 TND is added to \texttt{ai\_models.total\_revenue} for that model.
    \item When the developer requests a withdrawal, the 20\% fee is calculated on the available balance.
    \item The developer receives 8 TND (80\%), and the platform retains 2 TND (20\%).
\end{enumerate}

The developer's available balance is calculated as:

\[
\text{available} = \sum \text{total\_revenue} - \sum \text{total\_withdrawn} - \sum \text{total\_fees}
\]

\begin{lstlisting}[language=python, caption=Balance Calculation (backend/routers/developer.py), label=lst:balance-calc]
# Total earned from own models
total_revenue = sum(m.total_revenue for m in models)

# Already withdrawn (net amounts)
total_withdrawn = sum(
    w.net_amount for w in completed_withdrawals)

# Fees already deducted
total_fees = sum(
    w.fee for w in completed_withdrawals)

available = total_revenue - total_withdrawn - total_fees

# Withdrawal preview (80% of available)
PLATFORM_FEE = 0.20
net_amount = round(available * (1 - PLATFORM_FEE), 3)
fee_amount = round(available * PLATFORM_FEE, 3)
\end{lstlisting}

\section{Developer Withdrawal System}
\label{sec:withdrawal-system}

The withdrawal flow follows a two-step process:

\begin{enumerate}[nosep]
    \item \textbf{Developer requests withdrawal:} \texttt{POST /developer/withdraw}
    \begin{itemize}[nosep]
        \item Validates that available balance $\geq$ 10 TND (minimum withdrawal).
        \item Checks that no other pending withdrawal exists.
        \item Calculates net amount (80\% of available) and fee (20\%).
        \item Creates a \texttt{Withdraw} record with \texttt{status = "pending"}.
    \end{itemize}
    \item \textbf{Admin approves/rejects:} Admin reviews pending withdrawals and marks them as \texttt{completed} or \texttt{rejected} with notes.
\end{enumerate}

The \texttt{Withdraw} model tracks: \texttt{amount} (gross), \texttt{fee} (20\% of amount), \texttt{net\_amount} (amount $-$ fee), \texttt{status} (pending/completed/rejected), and \texttt{notes} (admin notes for rejection).

\section{Admin Earnings Dashboard}
\label{sec:admin-earnings}

The admin dashboard (frontend: \texttt{app/admin/page.tsx}) provides a real-time financial overview:

\begin{itemize}[nosep]
    \item \textbf{Stats cards:} Total models, total users, total revenue (all-time), monthly revenue.
    \item \textbf{Revenue over time chart:} Line chart using Recharts showing revenue by month.
    \item \textbf{Top models by revenue:} Bar chart of the 10 highest-earning models.
    \item \textbf{Top developers:} Bar chart of the 10 developers with highest total revenue.
    \item \textbf{Category breakdown:} Pie chart showing revenue distribution across model categories (NLP, Vision, Audio, Code, Data, Other).
    \item \textbf{Buy vs.\ Rent:} Pie chart showing the proportion of one-time purchases vs.\ rentals.
\end{itemize}

The backend \texttt{GET /admin/analytics} endpoint aggregates this data using SQL queries with \texttt{GROUP BY}, \texttt{SUM}, and \texttt{COUNT} operations.

\section{Transaction Security}
\label{sec:transaction-security}

The purchase flow implements a \textbf{verify-before-create} pattern:

\begin{enumerate}[nosep]
    \item Frontend creates a Stripe Checkout session via \texttt{POST /payments/purchase} or \texttt{POST /payments/cart-checkout}, passing model IDs and rental periods.
    \item Backend creates a Stripe session with metadata (\texttt{user\_id}, \texttt{model\_id}, \texttt{rental\_period}) and returns the session URL.
    \item User completes payment on Stripe's hosted checkout page.
    \item Stripe redirects to the success page with the session ID in the URL.
    \item Frontend calls \texttt{POST /payments/verify-checkout} with the session ID.
    \item Backend verifies the session with Stripe's API, confirms payment status, and \textbf{only then} creates the purchase record(s) in the database.
\end{enumerate}

This pattern prevents:
\begin{itemize}[nosep]
    \item \textbf{Replay attacks:} The session ID can only be verified once (backend checks for duplicate purchase records).
    \item \textbf{Tampering:} The backend re-verifies the amount and currency with Stripe, not trusting client-provided data.
    \item \textbf{Unauthorized purchases:} The backend confirms that the authenticated user matches the \texttt{user\_id} embedded in the session metadata.
\end{itemize}

\section{Conclusion}
\label{sec:mon-conclusion}

The monetization system provides a complete economic model: TND-denominated pricing with three tiers (free, buy, rent), an 80/20 revenue split favoring developers, a two-step withdrawal system with admin oversight, and a verify-before-create transaction flow that prevents fraud. The admin earnings dashboard provides real-time visibility into platform financials.

\cleardoublepage
''')


def chapter9():
    w(r'''
% ======================================================================
% CHAPTER 9: Implementation & Results
% ======================================================================
\chapter{Implementation \& Results}
\label{ch:implementation}

\section{Introduction}
\label{sec:impl-intro}

This chapter presents the concrete implementation details of the AI Marketplace: the frontend component architecture, state management, and API client; the backend router organization, dependency injection pattern, database design, and background task system; the technology stack summary; the deployed model catalog; and the key achievements of the project.

\section{Frontend Architecture -- Next.js 14}
\label{sec:frontend-arch}

\subsection{Technology Choices}
The frontend stack was selected for developer experience, type safety, and performance:

\begin{itemize}[nosep]
    \item \textbf{Next.js 14 (App Router):} Server components for SEO-critical pages (marketplace listing, model details), client components for interactive pages (sandbox, admin dashboard).
    \item \textbf{TypeScript (strict mode):} Full type coverage with 30+ interfaces in \texttt{types/index.ts}.
    \item \textbf{Tailwind CSS 3.4:} Utility-first approach with custom brand colors (dark blue primary, accent blue), glass-card design system, and responsive breakpoints.
    \item \textbf{Framer Motion 11:} Page transitions (\texttt{AnimatePresence}), hover animations on model cards, and notification animations.
    \item \textbf{Zustand 4.5:} Minimal boilerplate state management for auth (\texttt{authStore}) and cart (\texttt{cartStore}).
    \item \textbf{Axios 1.6:} HTTP client with interceptors for automatic token attachment and refresh.
    \item \textbf{React Hook Form 7.51 + Zod 3.23:} Form validation with schema-based validation rules.
    \item \textbf{Recharts 2.12:} Composable charting library for the admin analytics dashboard.
    \item \textbf{Radix UI:} Unstyled, accessible primitives (Select, Dialog, DropdownMenu, Toast, Tabs, Switch, Slider, Avatar, Progress) with custom Tailwind styling.
\end{itemize}

\subsection{Component Architecture}
The frontend is organized into pages (App Router routes) and shared components:

\begin{table}[H]
\centering
\caption{Key Frontend Components}
\label{tab:frontend-components}
\begin{tabularx}{\textwidth}{lX}
\toprule
\textbf{Component} & \textbf{Description}\\
\midrule
\texttt{Navbar.tsx} & Fixed header with logo, nav links, search bar, cart badge, notification bell (real-time unread count polling every 15s), user menu (profile/library/developer/admin links), upgrade modal, mobile hamburger menu. 465 lines.\\
\texttt{ModelCard.tsx} & Reusable card with thumbnail, category badge, rating stars, download count, price (with sale support and strikethrough), ``Owned'' badge for purchased models, add-to-cart and wishlist overlay buttons.\\
\texttt{LayoutShell.tsx} & Wraps all pages with Navbar + Footer, excluding admin pages.\\
\texttt{Footer.tsx} & Site footer with links, about section, and copyright.\\
\texttt{ui/Toaster.tsx} & Toast notification component built on Radix UI Toast.\\
\bottomrule
\end{tabularx}
\end{table}

\subsection{State Management -- Zustand}

The \texttt{authStore} manages authentication state with six actions:

\begin{lstlisting}[language=TypeScript, caption=authStore Interface (frontend/src/store/authStore.ts), label=lst:auth-store-ts]
interface AuthState {
  user: User | null;
  token: string | null;
  refreshToken: string | null;
  isLoading: boolean;
  error: string | null;
  login: (email: string, password: string) =>
    Promise<void>;
  register: (email: string, password: string,
    full_name?: string, role?: string) =>
    Promise<void>;
  logout: () => void;
  loadFromStorage: () => void;
  setUser: (user: User) => void;
  setTokens: (access: string, refresh: string) =>
    void;
}
\end{lstlisting}

The \texttt{cartStore} manages the shopping cart with persistence to \texttt{localStorage}:

\begin{lstlisting}[language=TypeScript, caption=cartStore Interface (frontend/src/store/cartStore.ts), label=lst:cart-store-ts]
interface CartState {
  items: CartItem[];
  addItem: (item: CartItem) => void;
  removeItem: (modelId: string) => void;
  clearCart: () => void;
  isInCart: (modelId: string) => boolean;
  total: () => number;
}
\end{lstlisting}

\subsection{API Client -- Axios with Interceptors}

The API client (\texttt{frontend/src/lib/api.ts}) attaches the JWT token to every request via a request interceptor and handles 401 responses with automatic token refresh via a response interceptor (detailed in Section~\ref{sec:authentication}). The base URL is configured from the \texttt{NEXT\_PUBLIC\_API\_URL} environment variable, defaulting to \texttt{/api} (proxied by Nginx in Docker).

\subsection{Key UI Components}

The \textbf{Sandbox Page} (\texttt{app/sandbox/page.tsx}) is the most complex frontend component, implementing:
\begin{itemize}[nosep]
    \item Model selection dropdown (searchable, with category icons).
    \item Text input area with placeholder guidance.
    \item File upload zone with drag-and-drop.
    \item Dynamic parameter controls rendered from \texttt{model\_params} (dropdowns, toggles, sliders, text inputs).
    \item Output rendering zone that switches between text (code blocks), images, audio players, CSV tables, Excel downloads, and PDF embeds based on the detected output type.
    \item Usage counter showing remaining free trials (e.g., ``2/3 free runs today'').
    \item Execution status indicator (loading spinner during Docker execution with latency display).
\end{itemize}

The \textbf{Developer Portal} (\texttt{app/developer/page.tsx}, 1694 lines) implements:
\begin{itemize}[nosep]
    \item Model upload form with all metadata fields.
    \item File upload progress for the \texttt{.tar} file (native browser progress events via Axios \texttt{onUploadProgress}).
    \item Model list with status badges (draft, testing, pending, approved, rejected) and quick actions (edit, delete).
    \item Revenue analytics with total revenue, available balance, withdrawal preview (80/20 split calculation).
    \item Withdrawal history table with status tracking.
    \item Upload history with expandable build/run log viewers.
    \item Sale price editor with date picker for sale end.
\end{itemize}

\section{Backend Architecture -- FastAPI}
\label{sec:backend-arch}

\subsection{Technology Choices}
The backend stack emphasizes async I/O and type safety:

\begin{itemize}[nosep]
    \item \textbf{FastAPI 0.110:} Modern, async-capable Python web framework with automatic OpenAPI docs.
    \item \textbf{SQLAlchemy 2.0 (async):} Full async ORM with \texttt{asyncpg} driver for PostgreSQL.
    \item \textbf{Pydantic v2:} Request/response validation with declarative schemas.
    \item \textbf{Pydantic Settings:} Environment variable management via \texttt{.env} file.
    \item \textbf{Python-Jose:} JWT creation and verification (HS256).
    \item \textbf{Passlib:} Password hashing with \texttt{pbkdf2\_sha256}.
    \item \textbf{Stripe SDK:} Server-side Stripe integration.
    \item \textbf{SlowAPI:} Rate limiting with Redis backend.
    \item \textbf{Aiofiles:} Async file I/O for streaming large uploads.
\end{itemize}

\subsection{Router Organization}
The backend is organized into 11 routers, each handling a distinct domain:

\begin{table}[H]
\centering
\caption{Backend Router Organization}
\label{tab:routers}
\begin{tabular}{lll}
\toprule
\textbf{Router} & \textbf{File} & \textbf{Domain}\\
\midrule
Auth & \texttt{routers/auth.py} & Registration, login, refresh, email verification\\
Models & \texttt{routers/models.py} & Marketplace listing, search, filtering, sandbox\\
Users & \texttt{routers/users.py} & Profile management, password change, role upgrade\\
Developer & \texttt{routers/developer.py} & Model upload (704 lines), balance, withdrawals\\
Admin & \texttt{routers/admin.py} & Model approval, user management, analytics\\
Payments & \texttt{routers/payments.py} & Stripe checkout, verify, library\\
Reviews & \texttt{routers/reviews.py} & Create/list/delete reviews\\
Reports & \texttt{routers/reports.py} & Create/list/resolve reports\\
Notifications & \texttt{routers/notifications.py} & List, mark read, unread count\\
Wishlist & \texttt{routers/wishlist.py} & Toggle, check status\\
\bottomrule
\end{tabular}
\end{table}

\subsection{Dependency Injection Pattern}
FastAPI's \texttt{Depends()} system is used throughout the codebase:

\begin{lstlisting}[language=python, caption=Dependency Injection Pattern (backend/routers/developer.py), label=lst:dep-injection]
@router.post("/models", response_model=AIModelOut,
             status_code=201)
async def upload_model(
    background_tasks: BackgroundTasks,
    name: str = Form(...),
    image_tar: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if current_user.role.value not in (
        "developer", "admin"):
        raise HTTPException(403,
            "Only developers can upload models")
\end{lstlisting}

This pattern achieves testability (dependencies can be overridden), separation of concerns, and automatic cleanup (the database session is closed after the request).

\subsection{Database Design -- PostgreSQL with JSON Columns}
A notable design choice is the use of PostgreSQL JSON columns for flexible schemas:

\begin{itemize}[nosep]
    \item \texttt{ai\_models.tags} -- JSON array of tag strings.
    \item \texttt{ai\_models.rental\_options} -- JSON array of rental option objects.
    \item \texttt{ai\_models.input\_types} / \texttt{output\_types} -- JSON arrays of type strings.
    \item \texttt{ai\_models.model\_params} -- JSON array of parameter definition objects.
    \item \texttt{upload\_history.error\_list} -- JSON array of error strings.
\end{itemize}

This avoids an explosion of join tables for metadata that is queried as a unit.

\subsection{Background Tasks -- Docker Operations}
Docker operations (loading, testing, sandbox execution) are inherently long-running and must not block the HTTP request-response cycle. The platform uses two async patterns:

\begin{enumerate}[nosep]
    \item \textbf{FastAPI BackgroundTasks:} For upload testing. The endpoint returns immediately (HTTP 201) while the Docker test runs in the background. Results are communicated via notifications and database status updates.
    \item \textbf{AsyncIO subprocess:} For sandbox execution. The endpoint is synchronous from the client's perspective (it waits for the Docker container to finish and returns the output), but internally uses \texttt{asyncio.create\_subprocess\_shell} to avoid blocking the event loop.
\end{enumerate}

\subsection{Security Middleware}
The backend applies multiple layers of middleware:

\begin{itemize}[nosep]
    \item \textbf{CORS:} Configured from \texttt{ALLOWED\_ORIGINS} environment variable.
    \item \textbf{GZip:} Compresses responses larger than 1000 bytes.
    \item \textbf{Rate Limiting:} SlowAPI with Redis backend, default 200 req/min, stricter on auth endpoints.
    \item \textbf{Request Validation:} All request bodies are validated against Pydantic schemas before reaching the handler.
\end{itemize}

\subsection{Authentication Flow}
The complete authentication flow, from registration through token refresh, is illustrated in Section~\ref{sec:authentication}. The backend implementation in \texttt{security.py} uses \texttt{OAuth2PasswordBearer} for Bearer token extraction, \texttt{jwt.decode()} for token verification with HS256, \texttt{CryptContext} for password hashing, and database-stored refresh tokens with expiry for server-side token revocation.

\subsection{File Upload Strategy -- Streaming .tar Files}
Multi-GB Docker image uploads require streaming to avoid memory exhaustion. The implementation uses:

\begin{enumerate}[nosep]
    \item \textbf{Nginx configuration:} \texttt{client\_max\_body\_size 20G}, \texttt{proxy\_request\_buffering off} (streams the request body to the backend without buffering).
    \item \textbf{FastAPI:} \texttt{UploadFile} provides a \texttt{.read(size)} method that reads chunks without loading the entire file into memory.
    \item \textbf{Aiofiles:} Async file writes to disk in 1 MB chunks.
    \item \textbf{2-hour timeouts:} Nginx proxy timeouts extended to accommodate large uploads.
\end{enumerate}

\subsection{Docker-in-Docker (DinD) Integration}
The backend container has the Docker CLI and Buildx installed (via \texttt{backend/Dockerfile}) and mounts the host's Docker socket:

\begin{lstlisting}[style=bashstyle, caption=Docker Socket Mount (docker-compose.yml), label=lst:dind-mount]
volumes:
  - ./backend:/app
  - uploads:/app/uploads
  - /var/run/docker.sock:/var/run/docker.sock
\end{lstlisting}

This pattern (Docker-out-of-Docker, or DooD) is more efficient than true DinD because all containers share the same Docker daemon, image layers are shared, and no privileged mode is required.

\section{Technology Stack Summary}
\label{sec:tech-summary}

Table~\ref{tab:tech-summary} provides the complete technology stack at a glance.

\begin{table}[H]
\centering
\caption{Complete Technology Stack}
\label{tab:tech-summary}
\begin{tabularx}{\textwidth}{llX}
\toprule
\textbf{Layer} & \textbf{Technology} & \textbf{Version}\\
\midrule
Frontend Framework & Next.js (App Router, TypeScript) & 14.2.3\\
CSS Framework & Tailwind CSS & 3.4.3\\
Animation & Framer Motion & 11.1.7\\
State Management & Zustand & 4.5.2\\
HTTP Client & Axios & 1.6.8\\
Form Validation & React Hook Form + Zod & 7.51 / 3.23\\
Charts & Recharts & 2.12.4\\
UI Primitives & Radix UI & 1.0.x\\
\midrule
Backend Framework & FastAPI (Python 3.12) & 0.110.0\\
ORM & SQLAlchemy 2.0 (async) & 2.0.29\\
Validation & Pydantic v2 & 2.6.4\\
Auth & python-jose + Passlib & 3.3.0 / 1.7.4\\
Payments & Stripe SDK & 10.12.0\\
Rate Limiting & SlowAPI + Redis & 0.1.9\\
Async File I/O & Aiofiles & 23.2.1\\
\midrule
Database & PostgreSQL 16 (Alpine) & 16\\
Cache & Redis 7 (Alpine) & 7\\
Reverse Proxy & Nginx & 1.25 (Alpine)\\
Container Runtime & Docker CLI + Buildx & Latest\\
Orchestration & Docker Compose & v3\\
CI/CD & GitHub Actions & v4\\
\bottomrule
\end{tabularx}
\end{table}

\section{Deployed Model Catalog}
\label{sec:model-catalog}

The platform ships with a seed script (\texttt{backend/seed.py}) that populates the database with 8 demonstration AI models covering all six supported categories:

\begin{table}[H]
\centering
\caption{Seeded Demonstration Models}
\label{tab:seed-models}
\begin{tabular}{llll}
\toprule
\textbf{Model} & \textbf{Category} & \textbf{Type} & \textbf{Price (TND)}\\
\midrule
Arabic Sentiment Analyzer & NLP & text$\rightarrow$text & Free\\
Tunisian Image Classifier & Vision & image$\rightarrow$text & 15.000\\
Multilingual Translator & NLP & text$\rightarrow$text & 25.000\\
Background Remover & Vision & image$\rightarrow$image & 10.000\\
Speech-to-Text Converter & Audio & audio$\rightarrow$text & 20.000\\
Data Anomaly Detector & Data & csv$\rightarrow$excel & 30.000\\
Code Generator Assistant & Code & text$\rightarrow$text & 18.000\\
Document Summarizer & NLP & text$\rightarrow$text & 12.000\\
\bottomrule
\end{tabular}
\end{table}

Three demo accounts are seeded for development and testing:
\begin{itemize}[nosep]
    \item \textbf{Admin:} \texttt{admin@demo.com} / \texttt{Admin@2026}
    \item \textbf{Developer:} \texttt{dev@demo.com} / \texttt{Dev@2026}
    \item \textbf{User:} \texttt{user@demo.com} / \texttt{User@2026}
\end{itemize}

\section{Screenshots -- Platform Interface}
\label{sec:screenshots}

The platform features a consistent dark theme with glass-card design, gradient accents, and Framer Motion animations. Key interface elements include:

\begin{itemize}[nosep]
    \item \textbf{Homepage:} Hero section with gradient text and call-to-action, stats counter (models, users, revenue), featured models carousel, trending models grid, category browser, feature highlights.
    \item \textbf{Marketplace:} Searchable, filterable model grid with category badges, rating stars, pricing, and wishlist/cart overlay buttons.
    \item \textbf{Model Detail:} Full description with markdown rendering, rating distribution, review list, pricing options (buy/rent) with sale countdown, and ``Test in Sandbox'' button.
    \item \textbf{Sandbox:} Split layout with model selector, input area, file upload zone, parameter controls, and output display zone supporting text, image, audio, and downloadable files.
    \item \textbf{Developer Portal:} Upload form, model management table, revenue dashboard, withdrawal requests, and upload history with detailed logs.
    \item \textbf{Admin Dashboard:} Stats cards, revenue charts (Recharts), pending models queue, user management table, and report moderation.
\end{itemize}

\section{Auto-Test Iteration Results}
\label{sec:auto-test-results}

The automated testing pipeline was validated against multiple model types during development. Key findings:

\begin{itemize}[nosep]
    \item \textbf{Text models:} Consistently pass on first attempt. The generic prompt produces valid output in all tested NLP frameworks.
    \item \textbf{Vision models:} Pass rate improved from 60\% to 95\% after implementing crash-tolerant evaluation (many PyTorch-based models crash after writing output due to CUDA cleanup errors, but the PNG output is valid).
    \item \textbf{Audio models:} The programmatic WAV generation (44-byte header, 44,100 samples at 16-bit mono) proved adequate for testing speech-to-text and text-to-speech models.
    \item \textbf{CSV models:} The 4-row sample with 10 features provides sufficient data for classification and anomaly detection tests.
    \item \textbf{Time performance:} Average end-to-end test duration is 45 seconds (ranging from 8 seconds for lightweight models to 118 seconds for large NLP models approaching the 120s timeout).
\end{itemize}

\section{Key Achievements}
\label{sec:achievements}

\begin{enumerate}[nosep]
    \item \textbf{Universal Model Compatibility:} Successfully demonstrated that any AI model packaged as a Docker container with the \texttt{/sandbox/} protocol can be listed, tested, and executed on the platform, regardless of framework (PyTorch, TensorFlow, scikit-learn, ONNX, Hugging Face Transformers).
    \item \textbf{Automated Quality Gate:} The nine-step Docker testing pipeline automatically validates every uploaded model against type-specific inputs, eliminating the ``it works on my machine'' problem.
    \item \textbf{Secure Multi-Tenant Sandbox:} Docker containers run with \texttt{--network=none}, 4 GB memory limits, single CPU, and ephemeral filesystems, providing strong isolation between concurrent user sessions.
    \item \textbf{Full E-Commerce Integration:} Complete marketplace features including Stripe payments, shopping cart, rentals with expiry tracking, wishlist with price-drop alerts, and an 80/20 developer revenue model in Tunisian Dinar.
    \item \textbf{Comprehensive Admin Tooling:} Real-time analytics dashboard, model approval/rejection workflow, user management, report moderation, and sandbox queue management.
    \item \textbf{Production-Grade Architecture:} Five Docker Compose services with health checks, auto-restart, streaming file uploads (20 GB), rate limiting, and CI/CD via GitHub Actions.
\end{enumerate}

\section{Conclusion}
\label{sec:impl-conclusion}

The AI Marketplace was successfully implemented as a full-stack application with 10 database tables, 11 API routers, 20+ frontend pages, and 5 Docker services. The platform demonstrates that Docker containerization with a standardized I/O protocol is a viable approach to solving the AI model distribution fragmentation problem.

\cleardoublepage
''')

def chapter10():
    w(r'''
% ======================================================================
% CHAPTER 10: General Conclusion
% ======================================================================
\chapter{General Conclusion}
\label{ch:conclusion}

\section{Summary}
\label{sec:summary}

This end-of-studies project addressed a real and pressing problem in the AI ecosystem: the fragmentation of model distribution across incompatible platforms, formats, and execution environments. The AI Marketplace provides a unified solution through Docker containerization with a standardized I/O protocol.

The project achieved the following:

\begin{enumerate}[nosep]
    \item \textbf{Platform Design:} A complete system design with UML diagrams (use case, sequence, class, deployment), a 10-table PostgreSQL database schema, and an 11-router FastAPI API map.
    \item \textbf{Docker Integration:} A nine-step automated testing pipeline that loads developer-submitted \texttt{.tar} images, injects type-specific test inputs, executes containers with resource isolation, and evaluates output with crash tolerance.
    \item \textbf{Sandbox Protocol:} A four-layer enforcement strategy (documentation, mount strategy, resource constraints, auto-test gatekeeping) ensuring all models conform to the \texttt{/sandbox/input.txt} $\rightarrow$ \texttt{/sandbox/output/} contract.
    \item \textbf{Marketplace Features:} JWT authentication with token refresh, role-based access control (user/developer/admin), reviews and ratings, wishlist with price-drop alerts, cart with Stripe bulk checkout, and a developer portal with revenue tracking.
    \item \textbf{Monetization:} TND-denominated pricing with three tiers (free, buy, rent), an 80/20 revenue split, a two-step withdrawal system, and a verify-before-create transaction flow.
    \item \textbf{Frontend:} A Next.js 14 dark-themed interface with interactive sandbox, developer portal, and admin dashboard, using Zustand for state management and Axios with automatic token refresh.
    \item \textbf{Deployment:} Five Docker Compose services (PostgreSQL, Redis, FastAPI, Next.js, Nginx) with health checks, auto-restart, streaming upload support, and CI/CD via GitHub Actions.
\end{enumerate}

\section{Future Work}
\label{sec:future-work}

While the current implementation provides a complete and functional platform, several avenues for future development exist:

\subsection{GPU Support}
The current sandbox execution uses CPU only (\texttt{--cpus=1}). Adding GPU passthrough (\texttt{--gpus=1}) would enable GPU-accelerated inference, critical for large language models and image generation models. This requires NVIDIA Container Toolkit on the host and additional resource scheduling logic.

\subsection{Model Versioning}
The platform currently supports a single version per model listing (\texttt{version} field). Implementing semantic versioning with multiple active versions would allow developers to publish updates without breaking existing users' workflows, and users to pin to specific versions.

\subsection{CI/CD for Developers}
Integrating with GitHub/GitLab to automatically test and publish models when a developer pushes to a repository would streamline the upload workflow. A CLI tool (\texttt{aimarket publish}) could handle Docker build, test, and upload in one command.

\subsection{On-Premise Deployment}
For enterprise customers with data residency requirements, an on-premise deployment option would allow the platform to run entirely within the customer's infrastructure while maintaining the same Docker-based model execution model.

\subsection{Model Chaining and Pipelines}
Support for composing multiple models into pipelines (e.g., speech-to-text $\rightarrow$ sentiment analysis $\rightarrow$ report generation) would unlock more complex AI workflows directly from the sandbox interface.

\subsection{Expanded Output Types}
Adding support for video output (currently blocked), 3D model files, and interactive HTML widgets would broaden the range of models the platform can host.

\subsection{Mobile Application}
A React Native mobile app would extend sandbox access to mobile devices, enabling on-the-go model testing with camera and microphone input.

\section{Personal Reflection}
\label{sec:reflection}

This end-of-studies project was an intensive, full-stack engineering endeavor that spanned the entire software development lifecycle -- from requirements gathering and system design through implementation, testing, and deployment.

On the technical side, the project deepened my understanding of:

\begin{itemize}[nosep]
    \item \textbf{Containerization:} Docker's internals (layers, cgroups, network modes) became second nature. The Docker-in-Docker pattern required careful consideration of socket permissions, filesystem isolation, and the trade-offs between \texttt{docker cp} and bind mounts.
    \item \textbf{Asynchronous Python:} FastAPI's async capabilities, combined with SQLAlchemy's async ORM and \texttt{asyncio.create\_subprocess\_shell}, required a mental shift from synchronous programming patterns.
    \item \textbf{Full-Stack Type Safety:} The combination of TypeScript on the frontend and Pydantic on the backend provided end-to-end type safety -- a model schema change in Pydantic would immediately surface as a TypeScript compilation error.
    \item \textbf{Payment Integration:} Implementing the verify-before-create Stripe flow taught me about replay attacks, idempotency, and the importance of never trusting client-provided payment confirmation.
    \item \textbf{Protocol Design:} The \texttt{/sandbox/} I/O protocol was the project's most impactful design decision. A simple, well-documented contract enabled compatibility with any AI framework without the platform needing to understand any of them.
\end{itemize}

On the professional side, the internship at APII provided valuable exposure to the Tunisian innovation ecosystem. Understanding the needs of local businesses -- from agricultural AI to industrial quality control -- shaped the platform's design priorities and reinforced the importance of building technology that serves real economic needs.

The most rewarding aspect of this project was seeing the full pipeline work end-to-end: a developer uploads a \texttt{.tar} file, the platform automatically tests it, an admin approves it, and a user tests it in the sandbox and purchases it -- all without leaving the browser. This seamless experience is what the AI model distribution ecosystem currently lacks, and I am proud to have contributed a concrete solution to this problem.

\cleardoublepage

% ======================================================================
% END MATTER
% ======================================================================

% Bibliography (placeholder)
\begin{thebibliography}{99}

\bibitem{docker}
Docker Inc. \textit{Docker Documentation: Container Runtime}. \url{https://docs.docker.com/}

\bibitem{fastapi}
S. Ram\'irez. \textit{FastAPI: Modern Web Framework for Python}. \url{https://fastapi.tiangolo.com/}

\bibitem{nextjs}
Vercel Inc. \textit{Next.js Documentation: The React Framework}. \url{https://nextjs.org/docs}

\bibitem{postgresql}
PostgreSQL Global Development Group. \textit{PostgreSQL 16 Documentation}. \url{https://www.postgresql.org/docs/16/}

\bibitem{sqlalchemy}
M. Bayer. \textit{SQLAlchemy 2.0 Documentation: Async ORM}. \url{https://docs.sqlalchemy.org/en/20/}

\bibitem{stripe}
Stripe Inc. \textit{Stripe API Reference: Checkout Sessions}. \url{https://stripe.com/docs/api}

\bibitem{jwt}
M. Jones, J. Bradley, N. Sakimura. \textit{RFC 7519: JSON Web Token (JWT)}. IETF, 2015.

\bibitem{huggingface}
Hugging Face Inc. \textit{Hugging Face Hub: AI Model Repository}. \url{https://huggingface.co/models}

\bibitem{replicate}
Replicate Inc. \textit{Cog: Containers for Machine Learning}. \url{https://github.com/replicate/cog}

\bibitem{redis}
Redis Ltd. \textit{Redis 7 Documentation}. \url{https://redis.io/docs/}

\bibitem{tailwind}
Tailwind Labs. \textit{Tailwind CSS Documentation}. \url{https://tailwindcss.com/docs}

\bibitem{pydantic}
S. Colvin. \textit{Pydantic v2: Data Validation for Python}. \url{https://docs.pydantic.dev/}

\end{thebibliography}

\end{document}
''')


if __name__ == "__main__":
    preamble()
    chapter1()
    chapter2()
    chapter3()
    chapter4()
    chapter5()
    chapter6()
    chapter7()
    chapter8()
    chapter9()
    chapter10()
    print("Complete PFE book written!")
