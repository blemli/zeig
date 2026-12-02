# zeig

*zeig den patienten anstatt ihn zu beschreiben*

<img src="zeig.svg" alt="zeig" width="420pt">

Stephan says "geh auf [zeig.problem.li](https://zeig.problem.li)" over the phone, the other side gets the one right download for their machine — and shows the patient.

## features

knows windows 7, 10 + 11, macos from big sur to tahoe, ubuntu, zorin, mint, omarchy, android, iphone · draws your desktop with the tool on it, in your light or dark · one big button, the steps show up once it is clicked · *anderes Betriebssystem* for when the guess is wrong · install steps drawn with an edding, per browser · *Diagnose*: what it found, with the os version if the browser admits it · a rescue ring that bops, and dives when poked · a flaschenpost · now and then a fish · after hours the sea lies flat and the ring sleeps · a sunk 404 · the footer counts its own lines · print mode: one sheet to put next to the keyboard · an easter egg · bots and agents get a 403 · a client nobody recognises is logged as critical, a wrong guess or a non-german visitor as warning · mobile friendly · dark mode

## why this app is fresh and hot

- one flask file, 117 lines, no database
- no images: every desktop, wallpaper and instruction is a hand-written svg
- `edding.py` wobbles every line on the server, so firefox and safari draw the same hand
- javascript only in one-liners: an ipad claiming to be a mac, steps that wait for the click, the sleeping sea, the easter egg. without it the page still works
- the opening hours are written once, on problem.li: zeig reads `problemli.yml` and parses "Mo–Fr 08:00–12:00 & 14:00–18:00"
- the backend is a yaml file: `zeig.yaml` holds every link and every sentence
- os version without asking the user: chromium is told to send it (`Critical-CH`)
- lossy udp logging to logli, rate-limited, cached per desktop + browser

## deploy

```bash
gh repo clone blemli/zeig
cd zeig
kamal setup   # first time only, afterwards: kamal deploy
```

Secrets come from 1password (`op signin`), see `.kamal/secrets`. DNS: `zeig.problem.li` → webhost.

## out of scope

the remote support itself ([ISL](https://www.islonline.com), soon self-hosted and branded as zeig) · typing the session code for you · chromeos · telling zorin from omarchy (nobody puts that in a user agent)
