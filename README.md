# zeig

*zeig den patienten anstatt ihn zu beschreiben*

<img src="zeig.svg" alt="zeig" width="420pt">

Stephan says "geh auf [zeig.problem.li](https://zeig.problem.li)" over the phone, the other side gets the one right download for their machine — and shows the patient.

## features

knows windows 10 + 11, macos, ubuntu, zorin, mint, omarchy, android, iphone · draws your desktop with the tool on it, in your light or dark · one big button · *anderes Betriebssystem* for when the guess is wrong · install steps drawn with an edding, per browser · a rescue ring that bops · bots and agents get a 403 · a client nobody recognises is logged as critical · mobile friendly · dark mode

## why this app is fresh and hot

- one flask file, 79 lines, no database
- no images: every desktop, wallpaper and instruction is a hand-written svg
- one line of javascript (an ipad claims to be a mac)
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
