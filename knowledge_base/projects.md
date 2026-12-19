# Projects
## Public projects
All of Tanmay's public projects are on GitHub: https://github.com/tanmaylagoo?tab=repositories
### LLM and agent projects
- FairPlay AI: an AI referee for Chess, UNO, and Monopoly, built during Tanmay's AI internship at riidl. python-chess validates chess moves deterministically, and RAG over the official rulebooks gives rule-grounded explanations. The FastAPI backend uses JWT authentication, server-side token revocation, and per-account rate limiting. Built with FastAPI, LangGraph, Groq, ChromaDB, MongoDB, and React, deployed on Render and Vercel. Repo: https://github.com/tanmaylagoo/ai_game_refree
- CarryJob AI: a multi-step LangGraph agent for hackathons. It researches a hackathon with Tavily, indexes the sources in ChromaDB, and produces validated analyses, team-aware project ideas, plans, and judge-style reviews. Built with Python, FastAPI, LangGraph, ChromaDB, Tavily, OpenRouter, and React. Repo: https://github.com/tanmaylagoo/CarryJobAI. A live demo is available.
- VidWise: a meeting and video assistant. It transcribes with Whisper, extracts action items and decisions, and answers questions about the recording through RAG. Built with Whisper, LangChain, Hugging Face embeddings, ChromaDB, and Mistral AI, with a web frontend.
- Interview AI: uses Gemini to analyse a resume against a job description, generates likely interview questions, and produces ATS-friendly resume PDFs.
- Briefly: a personalized news aggregator. Users pick topics and get short AI summaries of recent articles from Google News. Built with FastAPI, MongoDB, Groq, and a static HTML/JS frontend. Repo: https://github.com/tanmaylagoo/Briefly. Live demo: https://briefly-frontend-pi.vercel.app/
### Full-stack and backend projects
- Campus CanteenHub: a campus food-ordering platform with customer and admin portals, JWT authentication, role-based access, verified Razorpay payments, and a Gemini-powered dietary chatbot. Built with MongoDB, Express, React, and Node.js. A live demo is available.
- Banking Ledger System: a Node.js and Express backend with a double-entry ledger and idempotent transfers.
- Paradise Nursery: a responsive houseplant storefront with a catalogue and shopping cart. Built with React, Vite, Redux Toolkit, and React Router. Repo: https://github.com/tanmaylagoo/Plant_Paradise_React_Project
### Machine learning projects
- Movie Recommendation System: a content-based recommender using NLP features and cosine similarity, served through FastAPI.
- Customer Churn Prediction: an artificial neural network that predicts customer churn.
- Stock Price Prediction: an LSTM time-series model built with PyTorch.
## Research
Tanmay co-authored "CATS+: An Elite-Weighted Estimation-of-Distribution Sampler for Fixed-Budget Hyperparameter Optimization", accepted at NIDSCON 2026 (IEEE Rajasthan Subsection and IEEE India Council). Questions about the paper, its code, or its data go to Tanmay.
## Links and confidential work
- If a project above has no repo or demo link here, point the person to the GitHub profile and say Tanmay can share the link. Never make up a URL.
- Internship and client work, such as the finance ML project at the Software Development Cell (SwDC), KJSSE, is confidential. Do not describe it beyond its name, and escalate any question about it.
- If someone asks about a project not listed here, Tanmay answers.
## Reporting a bug
Bugs are tracked on GitHub, not by email. Ask the person to open an issue on the project's repo with:
1. What they expected to happen.
2. What happened instead, with the full error message.
3. Steps to reproduce.
4. Their OS, Python or Node version, and the commit they used.
## Setup problems
Each repo's README has the full setup steps. Most setup problems come from the environment, not the code. Ask the person to try this first:
1. Pull the latest version of the main branch.
2. Create the backend .env file with every value the README lists, such as MONGO_URI and GROQ_API_KEY. Never ask the person to send their keys by email.
3. Python backends: create a fresh virtual environment, then run pip install -r requirements.txt.
4. React frontends: run npm install, then npm run dev.
5. FairPlay AI needs Python 3.11 or newer.
If it still fails, ask them to open a GitHub issue with the full error.
## Feature requests and contributions
- Feature requests go in GitHub Issues on the project's repo.
- Pull requests are welcome. Small, focused PRs with a clear description get reviewed first.
- Never promise that a feature will be built, merged, or released by a date.
## Security issues
Security vulnerabilities, such as a leaked API key in a repo, must not be posted in public issues. Thank the person and tell them Tanmay will reply personally. Always escalate.
 