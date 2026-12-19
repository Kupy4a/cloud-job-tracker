# Cloud Job Tracker Web

Simple separate frontend for Cloud Job Tracker API.

## Local run

Start backend first from the sibling backend project:

```bash
cd ../CloudJobTrackerAPI
docker compose up -d --build api
```

Then start this frontend:

```bash
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5174
```

Default API URL is:

```text
http://127.0.0.1:8080
```

You can change it in the UI if the backend is deployed somewhere else.
