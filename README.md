# Ishank Mishra — Portfolio

**[Live Demo](https://ishank-dev-portfolio.vercel.app/) · [API health](https://ishank-dev-portfolio.vercel.app/api/health)**

The React portfolio uses a FastAPI contact service with a dedicated Neon PostgreSQL inbox. Build the client with `npm run build` after dependency installation. Copy the contents of `dist/` to `inbox/web/`. In `inbox/`, install `python -m pip install -r requirements.txt`, set a private server-side `DATABASE_URL` with TLS and run `python -m uvicorn main:app`. Visit `http://localhost:8000`. Deploy the prepared inbox directory with the FastAPI preset. Use a separate database per environment.

Only the database owner can list messages. In the Neon SQL editor, run `SELECT sent_at, name, email, message FROM inbox ORDER BY sent_at DESC`. The service sends no email. A sender may withdraw a submission before leaving the page. The next submission or health check clears messages older than 30 days. The form accepts four retained messages per address and 60 total per hour.


The [AI/ML portfolio](https://ishank2301.github.io/ai-engineer-portfolio/) is a separate static build. Its four release files live in `public/ai-engineer-portfolio/`, so the regular Pages build preserves it.


**[Pages edition](https://ishank2301.github.io/)**

Use Node 20 or later. Run `npm ci`, then `npm run dev` for development or `npm run build` and `npm run preview` to check the production bundle. No environment variables are required. The deployed inbox requires the Python service below. GitHub Actions publishes `dist/` from `main`.


A modern, responsive personal portfolio built with **Vite + React** and deployed to GitHub Pages via an automated GitHub Actions workflow.

---

## 📋 Table of Contents

- [Technologies Used](#technologies-used)
- [Features](#features)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Local Development](#local-development)
- [Building for Production](#building-for-production)
- [Deployment to GitHub Pages](#deployment-to-github-pages)
  - [Automatic Deployment (CI/CD)](#automatic-deployment-cicd)
  - [Manual Deployment (optional)](#manual-deployment-optional)
- [Customization](#customization)
- [Project Structure](#project-structure)
- [Contributing](#contributing)
- [License](#license)

---

## 🛠 Technologies Used

- **React** – UI library
- **Vite** – Build tool and development server
- **Tailwind CSS** – Utility-first CSS framework
- **GitHub Actions** – CI/CD for automatic deployment
- **GitHub Pages** – Hosting platform

---

## ✨ Features

- Fully responsive design
- Fast load times with Vite
- Automatic deployment on every push to `main`
- Clean, modern UI
- Easy to customize and extend

---

## 📦 Getting Started

### Prerequisites

- [Node.js](https://nodejs.org/) (v16 or later recommended)
- npm or yarn

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Ishank2301/Ishank2301.github.io.git
   cd Ishank2301.github.io

    Install dependencies:
    bash

    npm install

Local Development

Start the development server with hot reload:
bash

npm run dev

Open http://localhost:5173 to view it in your browser. The page will automatically reload when you make changes.
📦 Building for Production

To create an optimized production build:
bash

npm run build

The output will be generated in the dist/ folder. This folder is not committed to the repository because the GitHub Actions workflow builds and deploys it automatically.

You can preview the production build locally:
bash

npm run preview

🌐 Deployment to GitHub Pages

The site is deployed using GitHub Pages with a GitHub Actions workflow.
Automatic Deployment (CI/CD)

    Push the project to the main branch of your repository (Ishank2301/Ishank2301.github.io).

    In GitHub, go to Settings → Pages for the repository.

    Under Build and deployment, set the source to GitHub Actions.

    The workflow .github/workflows/deploy.yml runs automatically on every push to main.

    Once the workflow succeeds, the site will be available at https://ishank2301.github.io/.

    Note: The base option in vite.config.js is set to "/" for a user site. If you change the repository name, update the base accordingly.

Manual Deployment (optional)

If you prefer to deploy manually, you can build the project and use the gh-pages package or simply push the dist folder to the gh-pages branch. However, the automated workflow is recommended for simplicity.
🎨 Customization

To personalize the portfolio:

    Edit the content in src/ (e.g., components, data files).

    Update the public/ folder with your own images, favicon, etc.

    Modify the styles (Tailwind classes or CSS) to change the look and feel.

    Adjust the site title, description, and meta tags in index.html.

📁 Project Structure
text

.
├── public/                 # Static assets
├── src/                    # React components and styles
│   ├── assets/             # Images, fonts, etc.
│   ├── components/         # Reusable UI components
│   ├── App.jsx             # Main application component
│   └── main.jsx            # Entry point
├── .github/workflows/      # GitHub Actions deployment workflow
├── vite.config.js          # Vite configuration
├── package.json            # Dependencies and scripts
└── README.md               # Project documentation

🤝 Contributing

Contributions are welcome! If you have suggestions or improvements:

    Fork the repository.

    Create a feature branch (git checkout -b feature/your-feature).

    Commit your changes (git commit -m 'Add some feature').

    Push to the branch (git push origin feature/your-feature).

    Open a Pull Request.

📄 License

This project is open source and available under the MIT License.
💬 Contact

Created by Ishank Mishra.
Feel free to reach out via GitHub or LinkedIn (if applicable).
text


---

Simply copy the entire block above and paste it into your `README.md` file. You can remove or adjust sections like the "Technologies Used" or "License" as needed to match your actual project. If you don't have a `LICENSE` file, feel free to omit that section.

