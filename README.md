<div align="center">

<a href="#-start-in-two-commands"><img src="docs/hero.webp" width="100%" alt="The ClearCar home page: a scan rings out over an isometric Indian road while a Maruti 800 changes into a Mahindra Thar"></a>

# Know before you buy.

**Type a number plate. Get the records, a fair price, the next three years of upkeep,<br>and the message to send the seller.**

  <img alt="Next.js 16" src="https://img.shields.io/badge/Next.js-16-FF5A14?style=flat-square&logo=nextdotjs&logoColor=white&labelColor=111111">
  <img alt="React 19" src="https://img.shields.io/badge/React-19-FF5A14?style=flat-square&logo=react&logoColor=white&labelColor=111111">
  <img alt="FastAPI Python 3.13" src="https://img.shields.io/badge/FastAPI-Python%203.13-FF5A14?style=flat-square&logo=fastapi&logoColor=white&labelColor=111111">
  <img alt="Postgres Redis" src="https://img.shields.io/badge/Postgres-Redis-FF5A14?style=flat-square&logo=postgresql&logoColor=white&labelColor=111111">
  <img alt="Docker Compose" src="https://img.shields.io/badge/Docker-Compose-FF5A14?style=flat-square&logo=docker&logoColor=white&labelColor=111111">

<kbd>[**▶ Start**](#-start-in-two-commands)</kbd> &nbsp;
<kbd>[**What you get**](#-what-one-plate-tells-you)</kbd> &nbsp;
<kbd>[**How it works**](#-follow-a-plate-through-the-system)</kbd> &nbsp;
<kbd>[**Data sources**](#-what-is-real-and-what-is-demo)</kbd> &nbsp;
<kbd>[**Go live**](#-go-live)</kbd>

</div>

> [!IMPORTANT]
> Out of the box ClearCar shows **demo records**, and every report says so. Real records need a provider key: see [what is real and what is demo](#-what-is-real-and-what-is-demo).

<br>

## 🚦 Start in two commands

```bash
cp .env.example .env      # then set POSTGRES_PASSWORD (letters and digits)
docker compose up -d --build
```

Open **http://localhost:3000** and try `DL8CAF5032`. The API is at http://localhost:8000, with interactive docs at [/docs](http://localhost:8000/docs).

<details>
<summary><b>Port already taken?</b></summary>
<br>

Set `FRONTEND_PORT` or `BACKEND_PORT` in `.env`. When you change the backend port, change `NEXT_PUBLIC_API_URL` to match and build again. When you change the frontend port, change `CORS_ORIGINS`.

</details>

<details>
<summary><b>Run it without Docker</b></summary>
<br>

Needs Python 3.13 and Node 24. SQLite is used by default, and every setting is optional.

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn main:app --reload
```

```bash
cd frontend
npm ci
npm run dev
```

</details>

<br>

## 🔎 What one plate tells you

<table>
<tr>
<td width="50%"><img src="docs/check.webp" alt="The check page: registration number, asking price and photos beside a scanned car"></td>
<td width="50%"><img src="docs/report.webp" alt="A report for a Hyundai i20 with the one thing to settle before paying and a checklist"></td>
</tr>
<tr>
<td align="center"><b>Ask</b><br>A plate, and if you like a price and up to 6 photos</td>
<td align="center"><b>Decide</b><br>What to settle first, then what to check yourself</td>
</tr>
</table>

Open a card:

<details>
<summary><b>📄 Records</b></summary>
<br>

Owners, insurance, open loan, pending challans and blacklist status. BH numbers work too.

</details>

<details>
<summary><b>₹ Fair price</b></summary>
<br>

A price range in lakh, and how far the asking price sits above or below it.

</details>

<details>
<summary><b>🔧 Three years of upkeep</b></summary>
<br>

Expected service and repair cost by year, from the car's segment and age, plus any known faults for the model.

</details>

<details>
<summary><b>📷 Photo check</b></summary>
<br>

Finds visible damage when a model or an OpenAI key is set. Without one, the report says the photos could not be checked. It never invents damage.

</details>

<details>
<summary><b>🧭 State rules</b></summary>
<br>

Choose where you will register the car. ClearCar lists the NOC, road tax and forms you need, and warns about age limits in Delhi NCR.

</details>

<details>
<summary><b>💬 The message to the seller</b></summary>
<br>

A polite opening offer that raises the loan and challans by name. Copy it or open it in WhatsApp, in English or हिंदी.

</details>

<details>
<summary><b>🔗 Share and print</b></summary>
<br>

The share link leaves out your message to the seller. Print gives a clean PDF.

</details>


### The trust score

```mermaid
pie showData
    title 100 points
    "Records" : 30
    "Price" : 25
    "Damage" : 25
    "Upkeep" : 20
```

| A | B+ | B | C | D | F |
| :-: | :-: | :-: | :-: | :-: | :-: |
| 85 and up | 75 to 84 | 65 to 74 | 50 to 64 | 35 to 49 | below 35 |

With no asking price, Price gets 15 of 25. With no photo check, Damage gets 20 of 25.

<br>

## 🛣 Follow a plate through the system

```mermaid
flowchart LR
    P([DL8C AF 5032]):::hot --> W[Next.js site]
    W -->|create report| A[FastAPI]
    A --> D[(Postgres)]
    A -->|queue| R[(Redis)] --> C[Celery worker]
    A -.->|Redis down:<br>does the work itself| B[Background task]
    C & B --> S[Records, photos,<br>price, upkeep]
    S --> M[Score and<br>seller message] --> D
    W -->|asks until ready| A
    classDef hot fill:#FF5A14,stroke:#FF5A14,color:#111
```

<details>
<summary><b>What happens when a part fails</b></summary>
<br>

Each of these was tested by stopping the service.

| Stopped | What the buyer sees |
| --- | --- |
| Worker | The report waits, and completes when the worker is back |
| Redis | Creating the report takes about 8 seconds, then it completes normally |
| Postgres | "Something went wrong. Please try again." Works again once the database is back |
| Whole API | "Cannot reach the server. Check your connection and try again." |

</details>

<details>
<summary><b>API routes</b></summary>
<br>

Everything is under `/api/v1`. Routes marked ● share a limit of 10 requests a minute for each visitor.

| | Route | |
| --- | --- | :-: |
| `POST` | `/report/create` | ● |
| `GET` | `/report/{id}` | |
| `GET` | `/report/share/{token}` | |
| `POST` | `/upload/photos` | ● |
| `POST` | `/damage/analyze` | ● |
| `POST` | `/negotiate/generate` | ● |
| `GET` | `/price/check` | |
| `GET` | `/vehicle/history/{vehicle_number}` | ● |

</details>

<details>
<summary><b>Where things live</b></summary>
<br>

```text
frontend/
  app/                  pages: home, check, report, shared
  components/stage/     the moving road, raw WebGL2
  components/report/    the report and its actions
  lib/advice.ts         buying rules for each state
  public/configurator/  VANTA R, one self-contained page at /configurator
backend/
  routers/              the API
  services/             records, price, damage, upkeep, message
  tasks/                builds a report and scores it
  alembic/              database migrations
```

</details>

<br>

## 🏁 Fast by design

Measured on the home page, before and after the last round of work. The phone is simulated: 4 times slower processor, 1.6 Mbps.

| | Before | After |
| --- | --: | --: |
| Phone, main text painted | 2.8 s | **1.6 s** |
| Desktop, page blocked while loading | 165 ms | **9 ms** |
| Downloaded on a second visit | not cached | **10 KB** |
| Frames drawn on a 144 Hz screen | about 145 a second | **about 73** |

<details>
<summary><b>How</b></summary>
<br>

- The road starts only once the page is usable, and its three shaders compile side by side.
- Each picture loads when it comes near the view. Narrow screens skip the far trees.
- Pictures carry a version number, so browsers keep them for a year.
- Nothing is drawn while the road is off screen or motion is paused.
- The report page asks again every 0.4 seconds at first, then every 2 seconds.

</details>

<br>

## 🎛 What is real and what is demo

Nothing is invented silently. When a source is missing, the report says so.

| Feature | Needs | Without it |
| --- | --- | --- |
| Vehicle records | `RAPIDAPI_KEY`, or both `INVINCIBLE_OCEAN_*` keys | Labelled demo data if `USE_MOCK_RTO=true`, otherwise the records are shown as unavailable |
| Damage scan | `OPENAI_API_KEY` (photos are sent to OpenAI), or your own trained YOLO model at `backend/ml/damage_model/best.pt` (photos stay on your server) | "Photos could not be checked" |
| Trained price model | `backend/ml/price_model.joblib` | Estimate from typical depreciation |
| AI negotiation message | `OPENAI_API_KEY` | Message from a template |

No trained models are included. To train the price model, use a CSV with the columns `make, model, year, km_driven, fuel, city, selling_price`:

```bash
pip install -r requirements-ml.txt
python ml/train_price_model.py cars.csv ml/price_model.joblib
```

In Docker, also build the backend with `--build-arg REQUIREMENTS=requirements-ml.txt`.

<br>

## 🚀 Go live

<details>
<summary><b>Checklist before real buyers use it</b></summary>
<br>

- Set `USE_MOCK_RTO=false` and add a vehicle-records key.
- Set `NEXT_PUBLIC_API_URL` to the public API address. It is built into the frontend, so rebuild after changing it.
- Set `CORS_ORIGINS` to the public frontend address.
- Put an HTTPS proxy in front. Set `FORWARDED_ALLOW_IPS` to the proxy's address, or every visitor shares one rate limit.
- Anyone with a report's link can open it. The Share button makes a separate link without the negotiation message.
- `RATE_LIMIT_PER_MINUTE` is counted per API process.
- Uploaded photos are deleted when their report is done. Reports keep a reduced copy of each photo in the database.
- If you set `OPENAI_API_KEY`, say in your privacy policy that car photos and vehicle details go to OpenAI.
- A database made by an older version, before migrations were used, needs `alembic stamp head` once. Compare its schema with the migration first.

</details>

<br>

## 🎨 Under the paint

<table>
<tr>
<td width="72%"><img src="docs/configurator.webp" alt="The VANTA R configurator with a crimson sports car and colour choices"></td>
<td width="28%"><img src="docs/phone.webp" alt="The home page on a phone"></td>
</tr>
<tr>
<td align="center"><code>/configurator</code>, a concept car to play with</td>
<td align="center">The same road, on a phone</td>
</tr>
</table>

<details>
<summary><b>The stage</b></summary>
<br>

The isometric road on the home page, and the car on the check page, are one WebGL canvas (`frontend/components/stage/renderer.ts`). Every object is a picture in `frontend/public/stage/` with a second picture, `*-map.webp`, that stores how far along the road each pixel lies. That is what lets a car be sliced where the road ends. Sizes and anchor points are in `sprites.json`. The canvas stops drawing when it is off screen, and draws a single frame when motion is off.

Browsers keep these pictures for a year. After you change one, raise `ART_VERSION` in `renderer.ts`, or returning visitors see the old picture.

The pictures and the colour stills were rendered in Blender from [Maruti 800](https://sketchfab.com/3d-models/f9cf3f22dcbb49be946974df5bd94856), [Wagon R](https://sketchfab.com/3d-models/e6a63979813c4ee8953a740f05aa3d9e) and [Scorpio](https://sketchfab.com/3d-models/72d817ff5bb5467a9a4af5b8bcec3049) by Gouravsuthar, [Mahindra Thar](https://sketchfab.com/3d-models/f045413d71d743c58682881cb7421d64) by NEYCER and [Auto-rickshaw](https://sketchfab.com/3d-models/22f4f16b3d30497b827b74c5a2931099) by hariharan.htmfx, all CC BY 4.0. The footer must keep these credits. Car names and shapes belong to their makers. Trees, stones and ground are from [Poly Haven](https://polyhaven.com) (CC0). The kilometre stone and the cone are our own.

</details>

<details>
<summary><b>Motion</b></summary>
<br>

Motion is on for every visitor, including those whose device asks for less of it (`prefers-reduced-motion`). The pause button in the header turns it off and is remembered in the browser. To follow the device setting instead, change the default in `frontend/lib/prefsScript.ts`.

</details>

<details>
<summary><b>Hindi and state rules</b></summary>
<br>

The site is in English. On a report, the buyer can switch the advice and the seller message to Hindi.

- `frontend/lib/hi.ts` holds the Hindi advice, keyed by the English text. `npm test` fails if one is missing.
- `frontend/lib/advice.ts` holds the buying rules: NOC and road tax between states, BH numbers, vehicle age in Delhi NCR, renewal at 15 years. Review them when the rules change.

</details>

### Run the checks

```bash
cd backend && pytest
cd frontend && npm test && npm run lint && npm run typecheck && npm run build
```

<br>

## Credits

Car models by Gouravsuthar, NEYCER and hariharan.htmfx (CC BY 4.0), and nature from Poly Haven (CC0). Links are under [The stage](#-under-the-paint). Car names and shapes belong to their makers.

<div align="center"><sub>Always have a mechanic see the car before you pay.</sub></div>
