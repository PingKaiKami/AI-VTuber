# AI_Vtuber

Monorepo combining the AI VTuber frontend and backend.

| Folder | Source repo | Contents |
| --- | --- | --- |
| `frontend/` | [AI_Vtuber_frontend](https://github.com/PingKaiKami/AI_Vtuber_frontend) | Live2D Cubism Web SDK + samples |
| `backend/` | [AI_Vtuber_backend](https://github.com/PingKaiKami/AI_Vtuber_backend) | Python (Flask) — ChatGPT, TTS, emotion, VTube Studio |

Both original repos' commit histories are preserved here (imported with `git subtree`).
The original repos are not modified.

## Setup

API keys are read from environment variables (see `.env.example`):

- `OPENAI_API_KEY`
- `ELEVENLABS_API_KEY`

See `frontend/README.md` and `backend/` for each part's details.
