# AI Video Ad Agent: Full Project Plan

**Version 2. 27 December 2026.** New in 2: Easy mode with 3 taps, creative brain, expert rules, new quality system.
Status: ready to build. Prices were checked on 24–26 December 2026 and will change.

**How to use this file:** read parts 1 to 4 to understand the system. Give the whole file to your developer or AI coding tool, and build in the order shown in part 20.

## Contents

1. What we are building
2. Ten rules we never break
3. How a user makes an ad
4. The pipeline
5. How the pipeline saves money
6. Exact edits: change one thing only
7. Choosing the LLM: OpenAI, Claude or DeepSeek
8. Video, image and sound models
9. Brand Brain
10. The quality system
11. Templates, cinematic look and real-looking people
12. The agent: chat, tools and suggestions
13. System architecture
14. The project file
15. Database
16. Jobs, retries and speed
17. Screens
18. Every situation and what we do
19. Safety, law and platform rules
20. Build order
21. Costs
22. Test these first
23. What comes later
24. Sources

---

## What changed in version 2 (please read first)

We checked version 1.1 like a strict critic. It could make **clean** ads, but not yet **expert** ads, and it asked the user too much. These were the real gaps:

| # | Gap | Why it could destroy the system | Fix | Part |
|---|---|---|---|---|
| 1 | **Too many questions and approvals** | 5 questions and 5 approvals. People leave | **Easy mode:** 3 taps, usually 0 questions | 3 |
| 2 | **No real creative thinking** | Every LLM gives similar, safe ideas. That is the "AI ad" look | Creative brain with 8 different starting points | 4.1 |
| 3 | **AI chose the best idea** | One study of 480 ads found almost no link between AI scores and human results | AI removes bad ideas. People and expert rules choose | 4.1 |
| 4 | **We trusted the AI checker** | In one test, the best AI found about 10% of video mistakes. People found about 80% | Avoid risky shots first, then code checks, then a human eye | 10 |
| 5 | **Shots did not belong together** | Different light, place or face in each shot looks fake at once | World sheet and a cut check | 4.2 |
| 6 | **No editor's rhythm** | Every shot was 3 seconds. It feels like a slideshow | Cut on the music, change shot lengths | 4.3 |
| 7 | **No human expert inside** | "Looks like an expert made it" needs an expert's rules | Expert Playbook, made once, used in every ad | 4.4 |
| 8 | **Real footage was missing** | The most human video is real video | New shot kind: real clip | 5.1 |
| 9 | **Wrong model for simple shots** | Veo 3.1 gives only 720p for short clips, and Google has closed it in some of its own products | Gemini Omni 1.2 Flash, 1080p | 8 |
| 10 | **Project file could not store good editing** | No start point in a clip, no cut type, no world, no beats | New project file, tested | 14 |
| 11 | **The system forgot what the user likes** | The user repeats the same edits every time | Taste memory | 12 |

---

## 1. What we are building

A web app with an AI agent that makes professional, cinematic video ads. The user gives a brand name, a link or a photo and taps **Generate**. The agent does the rest: research, idea, script, pictures, video, voice, music and editing. The user can then change any single part by chat or by tapping.

**The problem we solve:** everybody can turn text into video now. Very few people can make an ad that feels like an expert made it. So our product is not the video model. It is the **creative thinking, the editing and the taste** around it.

**First customer type:** online shops. Their product pages already have photos, prices and reviews.

### In the first version

| Area | What is included |
|---|---|
| Accounts | **One owner account only** |
| LLM | User chooses **OpenAI, Claude or DeepSeek** with their own API key |
| Brand | Brand Brain: logo, colors, fonts, photos, facts, with sources |
| Ads | 6 to 30 seconds. Vertical 9:16 first, then 1:1 and 16:9 |
| Templates | 8 cinematic templates. The agent chooses, the user can change it |
| Editing | Chat edits, click and change, timeline, undo |
| Quality | Four layers: prevent, code, AI, human eye. Plus a "Will this pass?" check |
| Money | One price before the real video, a limit per ad and per month |
| Export | MP4 in 1080p, optional 4K, and a cover image |

### Not in the first version

Team accounts, billing and subscriptions, posting straight to Meta or TikTok, AI avatars that look like real people, and our own GPUs. The design leaves room for all of them.

### How we know it works

| Number | Goal |
|---|---|
| Taps from brand name to finished ad | 3 |
| Questions for a normal shop with a website | 0 |
| Our ads against real brand ads in a blind test | No more than 0.5 points lower (part 20.1) |
| Cost per **approved** ad, Balanced mode | $12 or less |
| Hero shots approved on the first draft | 50% at launch, 70% later |
| Text, logo and price edits that are exactly right | 100% |
| Ads the owner would really publish | 7 out of 10 |

---

## 2. Ten rules we never break

1. **The project file is the ad.** The MP4 is only an export. Every change edits the project file.
2. **Cheap before expensive.** Text, then pictures, then small drafts, then the final video.
3. **No paid video before one clear yes.** Only Full auto skips it, and never above the limit.
4. **AI video never writes text, prices or logos.** Our editor draws them.
5. **The real product photo is the truth.** The agent never invents a product.
6. **Only approved facts go in an ad.** No made-up claims, reviews or prices.
7. **Guess first, ask later.** Show the work, not a form. One price for the whole ad.
8. **Never pay twice.** Same request means the same saved result.
9. **Fix the smallest part.** Never remake the whole ad for one mistake.
10. **The user can always undo.**

---

## 3. How a user makes an ad

### 3.1 Easy mode (default): three taps

| Tap | The user sees | What happens behind |
|---|---|---|
| **1. Generate** | One box: brand name, link or photo | The agent researches, thinks, plans and builds a moving storyboard. About $1.25 |
| **2. Make my ad** | The moving storyboard, plus two other openings to swipe. One price for everything | Real video, checks, sound and editing |
| **3. Download** | The finished ad. "Tap anything that looks wrong" | Small fixes, then all sizes |

**No forms. No template choice. No prompt writing. No model choice.** The agent decides, and the user can change every decision later.

### 3.2 Guess first, ask later

The agent fills the brief itself and shows its guesses as small buttons above the storyboard:

> Product: **Cold brew** · For: **busy office workers** · Offer: **$4.50** · Feeling: **calm** · Length: **30 s**

Tap one to change it. Only the parts that depend on it are made again.

| Decision | Where the guess comes from |
|---|---|
| Main product | Best seller, first on the website, or most reviews |
| Audience and feeling | Words that customers use in reviews |
| Offer | A live offer on the website. If there is none, no offer is invented |
| Template, music, voice | Expert Playbook and what this user liked before |
| Length and size | 30 seconds, vertical |
| Quality mode | Balanced |

### 3.3 When the agent may stop and ask

Only four cases, and only **one question** at a time. This code was tested:

```ts
/** Easy mode asks nothing if it can guess. It returns ONE question, or null. */
export type Known = {
  brandMatches: number;          // how many brands fit the name
  hasRealProductPhoto: boolean;  // a service does not need one
  sellsService: boolean;
  strictTopic: boolean;          // health, money, alcohol, children
  strictProofGiven: boolean;
};
export function mustAsk(k: Known): string | null {
  if (k.brandMatches === 0) return 'We could not find this brand. Paste a link or drop a photo.';
  if (k.brandMatches > 1) return 'Which one is you?';                      // user taps a picture
  if (!k.sellsService && !k.hasRealProductPhoto) return 'Take one phone photo of your product.';
  if (k.strictTopic && !k.strictProofGiven) return 'This topic has strict ad rules. Which of these claims can you prove?';
  return null;                   // everything else is a guess the user can change later
}
```

A normal shop with a website gets **zero** questions.

**Why not zero questions always?** One Berkeley student study found that AI questions raise trust but also mental effort. So we ask only when a wrong guess would ruin the ad.

### 3.4 If the user does not like it

Do not ask "What do you want?". Show quick buttons:

> **Too serious · Too fast · Wrong product · Boring start · Looks fake · Show me something else**

Each button has a ready fix. "Boring start" makes new openings, not a new ad.

### 3.5 Three levels of control

| Mode | For | Stops |
|---|---|---|
| **Easy** (default) | Everybody | 1: before paid video |
| **Director** | People who want full control | Idea, storyboard, drafts, final |
| **Full auto** | Repeat ads for a known brand. Off by default | None, but never above the money limit |

### 3.6 Fewer money questions

- **One price for the whole ad**, not a price window for every click.
- The price already includes fixes. What we do not use is not spent.
- Edits under $0.25 just happen. The cost is shown small in the corner. The user can change this limit.
- Setup is done **once**: login, one LLM key and a monthly limit.

### 3.7 The permission line

No extra form. One small line under the button: *"By making this ad you confirm that you may advertise this brand."* We ask for proof only if something looks wrong, for example a famous brand with a different email.

---

## 4. The pipeline

```mermaid
flowchart TD
  A[TAP 1 Generate: name, link or photo] --> B[1 Brand Brain]
  B --> Q0{Must we ask one thing?}
  Q0 -->|almost never| ASK[One question]
  ASK --> C
  Q0 -->|no| C[2 Creative brain: 24 ideas to 3]
  C --> D[3 Script, shots, world sheet]
  D --> RISK[4 Risk check: change shots AI does badly]
  RISK --> E[5 Pictures]
  RISK --> S[5 Voice, music, sounds]
  E --> F[6 Cut on the music: moving storyboard]
  S --> F
  F --> G{TAP 2 Make my ad}
  G -->|quick button| C
  G -->|yes, one price| H[7 Small drafts]
  H --> CH[8 Code checks and AI check]
  CH -->|bad| PB[Fix once, then plan B]
  PB --> CH
  CH -->|good| I[9 Final shots]
  I --> W[10 Cut check: do the shots belong together?]
  W --> J[11 Edit: text, color, sound, film look]
  J --> V{User watches and taps what looks wrong}
  V -->|fix this part| X[Smallest fix]
  X --> J
  V -->|TAP 3 Download| Z[12 Export]
  Z --> L[13 Learn: taste, first-try score]
```

### Every stage in detail

| # | Stage | Comes out | Who does it | Cost |
|---|---|---|---|---|
| 1 | Brand Brain | Brand Card and guessed brief | Context.dev, Firecrawl, fast LLM | about $0.02 |
| 2 | Creative brain | 3 very different directions | Smart LLM, expert rules | about $0.15 |
| 3 | Script and shots | Project file and world sheet | Smart LLM | about $0.15 |
| 4 | Risk check | Safer shots and plan Bs | Code, expert rules | $0 |
| 5 | Pictures and sound | 1K pictures, voice, music, sounds | Nano Banana 3, ElevenLabs | about $0.75 |
| 6 | Moving storyboard | Preview, cut on the beat | Our code | $0 |
| 7 | Drafts | 480p clips | Kling 4.5 draft | $0.20 per 3 seconds |
| 8 | Checks | Good, or one clear problem | Code + vision LLM | about $0.02 |
| 9 | Finals | 1080p clips | Kling 4.5 final | $0.74 per 3 seconds |
| 10 | Cut check | Matched light and color | Code | $0 |
| 11 | Edit | Finished ad | Remotion, FFmpeg | $0 |
| 12 | Export | MP4 files, cover | Remotion, FFmpeg | a few cents |
| 13 | Learn | Better next ad | Database | $0 |

**Drafts in Easy mode:** they appear one by one in the player. The user *may* tap a bad one. If the user does nothing, the system continues. Silence means yes.

### What happens when a stage fails

| Stage | Plan B |
|---|---|
| Website cannot be read | Use brand data and web search. If that fails too, ask for one photo or file |
| LLM sends broken data | One repair try, then use the second LLM if a key is saved |
| Picture has the wrong product | Stronger product reference, then the real photo |
| Draft is bad twice | Use the shot's plan B, such as a motion still or a real clip |
| Video service is down | Keep the job waiting, tell the user, offer the second model |
| Export fails | Try again once. All parts are saved, so nothing is paid again |

### 4.1 The creative brain

This is the most important new part. A beautiful video of a boring idea is still a boring ad.

**The problem:** many studies show that LLM ideas look alike. If we ask once for "3 ad ideas", every shop gets the same ad.

**Step 1. Find one true thing.** Read reviews and find a human truth, not a product feature. Shape: *"People ... , but ... "*

**Step 2. One promise, one feeling.** If the ad says three things, people remember nothing.

**Step 3. Make 24 ideas from 8 different starting points,** 3 from each, in separate requests so they cannot copy each other:

| Start | Question |
|---|---|
| Customer moment | When exactly do they need this? |
| The enemy | What small problem does it beat? |
| Contrast | What is the opposite of this product's world? |
| Silent proof | How can we show it without one word? |
| Object's view | What does the product see? |
| Exaggerate | What if the benefit were 100 times bigger? |
| Ritual | What small habit is around it? |
| Honest humor | What does everybody think, but nobody says? |

**Step 4. Kill bad ideas.** AI is good enough for these yes or no questions:

1. **Swap test:** if a rival's logo fits the same ad, kill it.
2. Is it true and can we prove it?
3. Is it clear without sound?
4. Can AI or real clips show it well (part 4.5)?
5. Is it on the cliché list? ("Start your day right", "Elevate your ...", "Unlock ...", slow-motion smile at the camera)

**Step 5. Keep 3 that are really different,** from 3 different starting points. The LLM does **not** name a winner. The order comes from the Expert Playbook and from what real users choose. The user simply sees the first one and can swipe.

**Example: same product, two levels**

| Normal AI ad | Our goal |
|---|---|
| "Start your day right with our premium cold brew." Woman smiles, coffee, logo | **Truth:** people rush even the drink that should slow them down |
| Fits every coffee brand | **Idea:** the city rushes past. Suddenly silence. One drop falls slowly. *"Everything is fast. This took eighteen hours."* |

### 4.2 World sheet: all shots belong together

Before any picture, the agent writes one sheet for the whole ad: place, time of day, where the light comes from, lens, colors, people, clothes and props. **Every** picture and video prompt starts with this same text.

- One picture of the place is made first. All other pictures use it as a reference.
- People get one approved character sheet.
- If a person walks to the right, they keep going right in the next shot.
- **Cut check:** code compares brightness and color on both sides of each cut. Small differences are corrected. For big ones, only that shot is made again.
- **Test also:** Kling 4.5 can make several shots in one video. That may keep the same face and place better, but one bad shot spoils all of them. Compare both ways in Step 0.

### 4.3 The editor's brain: rhythm

1. Choose the music **before** final timing, and ask the music model for a known speed.
2. Find the beats, then move each cut to the nearest beat.
3. Change shot length on purpose: for example 1.0, 0.8, 2.6, 1.2 seconds. The code rejects flat rhythm.
4. Cut **during** a movement, not after it. It hides the join.
5. Put one moment of silence before the most important second.
6. Start late, leave early: remove the first and last slow parts of each clip.

```ts
/** Move each cut to the nearest music beat, if the beat is close. Returns new shot lengths. */
export function cutOnBeat(lengths: number[], beats: number[], maxMove = 0.35, shortest = 0.6): number[] {
  const total = lengths.reduce((a, b) => a + b, 0);
  const cuts: number[] = [0];
  let t = 0;
  for (let i = 0; i < lengths.length - 1; i++) {
    t += lengths[i];
    const near = beats.reduce((a, b) => (Math.abs(b - t) < Math.abs(a - t) ? b : a), Infinity);
    const ok = Math.abs(near - t) <= maxMove && near - cuts[i] >= shortest && total - near >= shortest;
    cuts.push(ok ? near : Math.max(t, cuts[i] + Math.min(shortest, lengths[i])));
  }
  cuts.push(total);
  return cuts.slice(1).map((c, i) => +(c - cuts[i]).toFixed(3));
}

/** Boring rhythm test: true if almost all shots have the same length. */
export const flatRhythm = (l: number[]) => {
  const m = l.reduce((a, b) => a + b, 0) / l.length;
  return Math.sqrt(l.reduce((a, b) => a + (b - m) ** 2, 0) / l.length) / m < 0.2;
};
```

Finding the beats (Python). On test music it was right to about 0.03 seconds, which is one video frame. Real songs still need a test:

```python
import numpy as np, librosa
from scipy.signal import butter, sosfilt

def beats(path: str, bpm: float) -> list[float]:
    """We ask the music model for a known speed (bpm). Then we only need to find where the first beat is."""
    y, sr = librosa.load(path, sr=22050)
    hop = 256
    low = sosfilt(butter(4, 150, 'low', fs=sr, output='sos'), y)       # listen only to the drum and bass
    power = np.array([np.sum(low[i:i + hop] ** 2) for i in range(0, len(low), hop)])
    env = np.maximum(0, np.diff(power, prepend=power[0]))              # moments when it gets louder
    best = (-1.0, bpm, 0.0)
    for speed in np.arange(bpm * 0.97, bpm * 1.03, 0.25):          # the model may be a little off
        step = 60 / speed
        for start in np.arange(0, step, 0.01):
            i = np.round(np.arange(start, len(y) / sr, step) * sr / hop).astype(int)
            score = env[i[i < len(env)]].mean()
            if score > best[0]: best = (score, speed, start)
    _, speed, start = best
    return [round(float(t), 3) for t in np.arange(start, len(y) / sr, 60 / speed)]
```

### 4.4 Expert Playbook: a human expert inside the system

An AI alone cannot give us "made by an expert". So one good ad director and one video editor write their knowledge **once**, and every ad uses it.

| What they make | How many to start |
|---|---|
| Plans of great ads: story, shot sizes, exact cut times, why it works | 50 |
| Rules: "never show the logo before the feeling", "close-up after wide" | 40 |
| Clichés we never use | 100 |
| Looks: light, color, grain, letters | 12 |
| Shots that AI makes well, and shots it makes badly | 60 |

**We save only the structure of great ads, never their pictures, music or words.**

The experts also score our first 20 ads. We believe this will help more than a more expensive video model. Test it in Step 0.

### 4.5 Risk check: do not film what AI does badly

In one 2026 test of physical actions, more than 80% of AI videos had at least one mistake that people could see. So we plan around it.

| Risk | Examples | Rule |
|---|---|---|
| **High** | Hands opening things, eating, pouring for a long time, people touching, mirrors, readable text, crowds up close, talking to the camera | One per ad at most, and always with a plan B |
| **Medium** | Walking, one slow drop, cloth, animals, one hand holding | Short: 1 to 2 seconds |
| **Low** | Places, light, steam, slow camera on objects, close-up of materials | Free to use |

Often a **cut** solves it: show the hand moving, cut, show the open bottle.

---

## 5. How the pipeline saves money

Video seconds are the real cost, not LLM tokens. A full ad uses about $0.15 to $1 of LLM, but $6 to $38 in total. So we save in this order.

### 5.1 Five kinds of shots (the biggest saving)

Real ads are not 30 seconds of filmed action. They mix filmed shots with product close-ups, text and end cards. Only some of these need AI video.

| Kind | Use it for | How it is made | Cost for about 3 seconds |
|---|---|---|---|
| **Real clip** | City, nature, crowds, hands at work | The user's own video, or free stock from Pexels with no logos or known faces | $0 |
| **Hero** | Product in action, people, emotion | Kling 4.5: drafts, then 1080p | $1.34 with 3 drafts |
| **Simple** | Background, place, mood, texture | Gemini Omni 1.2 Flash, 1080p | $0.31 per try |
| **Motion still** | Product beauty shot, detail, food | One strong picture; our code moves the camera, light and dust | picture only, about $0.10 |
| **Design** | Price, offer, logo, end card | Our code and the **real product photo** | $0 |

**Always try a real clip first.** Real video looks human because it is real, and it costs nothing. It must get the same color and film look as the other shots.

**Standard mix for a 30-second ad:** 4 hero, 2 simple, 2 real clips, 2 motion stills and 2 design shots, with different lengths.

A motion still must have at least two moving things (camera plus light, steam, dust or focus). If it looks like a slideshow, it must be made again.

### 5.2 Drafts only when they help

A draft costs about 27% of a final. So a draft saves money only if we expect about 1.5 tries or more. This function decides, and it was tested with the real prices:

```ts
// All prices in credits. 1 credit = $0.01.
export const PRICE = {
  klingDraft: (s: number) => Math.max(20, Math.ceil(s * 6.6)),    // Kling 4.5, 480p
  klingFinal: (s: number) => Math.max(74, Math.ceil(s * 24.6)),   // Kling 4.5, 1080p
  omniFlash:  (s: number, refs = 1) => Math.ceil(s * 10) + refs,  // Gemini Omni 1.2 Flash, 1080p
  aleph:      (s: number) => Math.max(56, Math.ceil(s * 28)),     // edit a finished shot
};

/** Is a draft worth it? triesNeeded = average tries for this recipe. */
export const useDraft = (s: number, triesNeeded: number) =>
  triesNeeded * PRICE.klingDraft(s) + PRICE.klingFinal(s) < triesNeeded * PRICE.klingFinal(s);

/** Rank recipes: chance of success per credit. New recipes start at 50%. */
export const recipeScore = (wins: number, tries: number, credits: number) =>
  ((wins + 2) / (tries + 4)) / credits;
```

Example for a 3-second shot that needs 3 tries: with drafts it costs $1.34. Without drafts it costs $2.22.

### 5.3 More savings

| Trick | How it works |
|---|---|
| **One clip, two cuts** | Kling's shortest clip is 3 seconds. If the ad needs two 1.5-second cuts of the same scene, take both from one clip |
| **Plan exact seconds** | Never make 5 seconds when the ad uses 3 |
| **Lock both ends** | Give the video model a first **and** last picture. Fewer surprises, fewer tries |
| **Mute the AI video** | We add our own voice, music and sounds, so all shots match |
| **Same request, same result** | Each request gets a fingerprint. If we already made it, reuse it for $0 |
| **Brand library** | Save clean product pictures and good clips. A new sale ad may need only new text |
| **4K at the very end** | Upscaling 30 seconds costs about $1.80 |
| **Check inputs first** | Runway does not refund requests that its safety filter blocks at input. Check text and pictures before sending |
| **Test for free** | `MEDIA_MODE=mock` returns sample files, so we can build the app without paying |

### 5.4 LLM savings

1. **Fixed part first.** Every request in the same step starts with the same rules, template and Brand Card. Providers charge far less for repeated text.
2. **Send changes, not the whole file.** The agent answers with a small patch (part 6).
3. **Fast model for small jobs, smart model for creative jobs.**
4. **One model per step.** Changing the model in the middle of a chat loses the saved text and costs more.
5. **Limits.** Every step has a maximum answer length and one repair try.

### 5.5 First-try score (our long-term advantage)

Each shot has a recipe name such as `pour | kling_4_5 | push_in | glass`. We save how many tries it needed. The planner prefers recipes with the best score per credit, and `recipeScore` above does this. New recipes start at 50%, so they still get a chance.

After many ads, the system knows what works the first time. Rivals cannot copy that easily.

### 5.6 The money guard

```
one price for the ad  ->  one yes  ->  hold money for each job  ->  run  ->  spend  ->  release the rest
```

- The database holds the money **before** the job starts. Two fast clicks cannot pass the limit.
- The one price includes fixes. The user pays attention once, not twenty times.
- **Storyboard first in small size.** 1K pictures, one per shot. Only approved pictures become 2K. This makes the storyboard cost about $1.25.
- At 80% of the limit, the agent warns the user and suggests cheaper choices.
- At 100%, paid work stops. Free edits still work.

---

## 6. Exact edits: change one thing only

The agent must always use the **lowest level** that can do the job.

| Level | The user asks for | What we do | Cost | Exact? |
|---|---|---|---|---|
| 0 | New price, text, logo, color of text, position | Change the project file | $0 | 100% |
| 1 | Cut shorter, change order, music lower | Change the project file | $0 | 100% |
| 2 | New voice line or music | Remake that sound only | $0.03–$0.10 | 100% for the rest |
| 3 | Change the color or brightness of one object | Find the object, change only its pixels | about $0.03 | Outside is locked |
| 4 | Replace an object or background | Aleph 2.0 edit, then pixel lock | $0.84 for 3 seconds | Outside is locked |
| 5 | Different action or camera | New picture, new draft, new final | about $1.00–$1.20 | Only this shot changes |
| 6 | Different idea | New storyboard | about $1.25 before video | New ad |

### 6.1 Patches

The agent never rewrites the project. It sends a small patch, like this one that changes a price:

```json
[
  { "op": "test", "path": "/texts/1/id", "value": "t2" },
  { "op": "replace", "path": "/texts/1/text", "value": "$3.90" }
]
```

The `test` line checks that we are changing the right text. If it does not match, nothing changes. Items marked `locked: true` cannot be changed by the agent unless the user names them.

### 6.2 Pixel lock (how "only the bottle" really works)

AI edit tools say they keep everything else the same, but we do not only trust that. We lock it ourselves:

1. The user clicks an object, or types its name.
2. **SAM 3** finds that object in every frame and makes a mask.
3. For a color change, our code changes only the masked pixels. For a bigger change, **Aleph 2.0** edits the shot.
4. We put **only the masked area** of the new video on top of the old video.

```bash
ffmpeg -y -i old.mp4 -i new.mp4 -i mask.mp4 -filter_complex "
[2:v]format=gray,dilation,dilation,gblur=sigma=3,split=2[m1][m2];
[m2]scale=iw/2:ih/2[mc];
[mc]split=2[mu][mv];
[0:v]format=yuv420p,extractplanes=y+u+v[oy][ou][ov];
[1:v]format=yuv420p,extractplanes=y+u+v[ny][nu][nv];
[oy][ny][m1]maskedmerge[y];
[ou][nu][mu]maskedmerge[u];
[ov][nv][mv]maskedmerge[v];
[y][u][v]mergeplanes=0x001020:yuv420p[out]" \
-map "[out]" -map "0:a?" -c:v libx264 -crf 0 -c:a copy locked.mkv
```

This command was tested. Before final compression, the pixels outside the mask had **zero change**.

**Limits, so we stay honest:**
- It works best when the new object has a similar shape and place.
- Shadows and reflections are outside the object. Make the mask a little bigger, or include them.
- The old video, new video and mask must have the same size, length and frame rate. Fix this first if the tools return something different.
- If the edges look wrong, move up to level 5.

### 6.3 Do it, or show the choice

Levels 0 to 3 just happen, with Undo. From level 4, show the best choice first:

> You want a different bottle.
> **A. New bottle in the same shot: $0.84, the rest stays.** (recommended)
> B. Film the shot again: about $1.10, may look a little different.

---

## 7. Choosing the LLM: OpenAI, Claude or DeepSeek

The user adds an API key in Settings and picks one provider. Advanced users can pick a different one for each step.

### 7.1 Models and prices (per 1 million tokens)

| Provider | Job | Model name | Input | Repeated input | Output |
|---|---|---|---|---|---|
| **OpenAI** | Fast + pictures | `gpt-6-luna` | $0.10 | $0.01 | $0.50 |
| | Smart | `gpt-6.2-sol` | $2.00 | $0.10 | $10.00 |
| **Claude** | Fast + pictures | `claude-haiku-5-5` | $0.10 | $0.01 | $0.50 |
| | Smart | `claude-sonnet-5-6` | $2.00 | $0.10 | $10.00 |
| **DeepSeek** | Fast + pictures | `deepseek-flash` | $0.15 / $0.30 | $0.003 / $0.006 | $0.60 / $1.20 |
| | Smart | `deepseek-v4-pro` | $0.66 / $1.32 | $0.022 / $0.044 | $1.98 / $3.96 |

DeepSeek shows normal / busy-hour prices. Busy hours are 01:00–04:00 and 06:00–10:00 UTC, Monday to Friday. In UTC+5 that is 06:00–09:00 and 11:00–15:00.

Haiku costs more when one prompt is over 100,000 tokens, and OpenAI's GPT-6 models cost more above 272,000. Our prompts should stay far below both.

### 7.2 LLM cost for one ad (our estimate)

| Provider | Normal | If the model thinks a lot |
|---|---|---|
| OpenAI | about $0.46 | about $1.04 |
| Claude | about $0.46 | about $1.04 |
| DeepSeek, normal hours | about $0.14 | about $0.27 |
| DeepSeek, busy hours | about $0.28 | about $0.53 |

**What this means:** changing the LLM saves about $0.30 to $0.80 per ad. So choose the one that writes the best ads, not the cheapest one.

### 7.3 Which LLM does which step

| Step | Level |
|---|---|
| Read website, sort facts, understand chat commands | Fast |
| Ideas, script, shot plan, video prompts, chat edits | Smart |
| Check pictures and frames | Vision |
| Final check | Smart. With DeepSeek, use `deepseek-flash`, because `deepseek-v4-pro` cannot see pictures |

### 7.4 Fair test before choosing a default

Do not guess which LLM is best. Write 20 briefs, run all three, hide the names and let 3 people choose the best **idea** and the best script. Do not let an LLM be the judge. Make the winner the default.

### 7.5 One adapter for all three

This code was type-checked and tested with fake answers. It has not yet been run with real keys. It uses AI SDK 7.

```ts
import { generateText, NoObjectGeneratedError, Output, type LanguageModel, type ModelMessage } from 'ai';
import { createOpenAI } from '@ai-sdk/openai';
import { createAnthropic } from '@ai-sdk/anthropic';
import { createDeepSeek } from '@ai-sdk/deepseek';
import { z } from 'zod';

export type Provider = 'openai' | 'claude' | 'deepseek';
export type Tier = 'fast' | 'smart';

// Model names live in ONE place. Update them here only.
export const MODELS: Record<Provider, Record<Tier | 'vision', string>> = {
  openai:   { fast: 'gpt-6-luna',       smart: 'gpt-6.2-sol',       vision: 'gpt-6-luna' },
  claude:   { fast: 'claude-haiku-5-5', smart: 'claude-sonnet-5-6', vision: 'claude-haiku-5-5' },
  deepseek: { fast: 'deepseek-flash',   smart: 'deepseek-v4-pro',   vision: 'deepseek-flash' },
};

function getModel(p: Provider, id: string, apiKey: string): LanguageModel {
  if (p === 'openai') return createOpenAI({ apiKey })(id);
  if (p === 'claude') return createAnthropic({ apiKey })(id);
  return createDeepSeek({ apiKey })(id);
}

export async function askJson<T>(o: {
  provider: Provider; tier: Tier | 'vision'; apiKey: string;
  stable: string;                      // rules + template + Brand Card. Never changes in a project.
  messages: ModelMessage[];            // the small part that changes
  schema: z.ZodType<T>; maxOutputTokens?: number;
}): Promise<{ data: T; usage: { fresh: number; cached: number; out: number } }> {
  const id = MODELS[o.provider][o.tier];
  const run = (extra: ModelMessage[] = []) => generateText({
    model: getModel(o.provider, id, o.apiKey),
    instructions: {
      role: 'system', content: o.stable,
      // Claude needs this mark to cache. OpenAI and DeepSeek cache by themselves.
      providerOptions: { anthropic: { cacheControl: { type: 'ephemeral' } } },
    },
    messages: [...o.messages, ...extra],
    output: Output.object({ schema: o.schema }),
    maxOutputTokens: o.maxOutputTokens ?? 6000,
  });

  let r;
  try { r = await run(); }
  catch (e) {
    if (!NoObjectGeneratedError.isInstance(e)) throw e;   // wrong key, no internet: do not pay again
    r = await run([{ role: 'user', content: `Your last answer was not valid: ${String(e).slice(0, 400)}. Send only valid JSON.` }]);
  }                                                       // one repair try only
  const cached = r.usage.inputTokenDetails?.cacheReadTokens ?? 0;
  return {
    data: r.output as T,
    usage: { fresh: (r.usage.inputTokens ?? 0) - cached, cached, out: r.usage.outputTokens ?? 0 },
  };
}
```

**Notes**
- When Claude is chosen, the fixed text needs a cache mark, which the code adds. Very short text is not cached.
- DeepSeek gets the data format inside the prompt and is less strict about it, so always check the answer with Zod. The code does this.
- DeepSeek thinks by default, and thinking counts as output. Turn it off for small jobs.
- Some clients may not allow their data to go to certain providers. Show the chosen provider clearly in Settings.

---

## 8. Video, image and sound models

We use **Runway Dev** as the main media service, because one key gives us Kling, Gemini Omni, Seedance, Aleph, image models and ElevenLabs. **fal.ai** is the second key, for SAM 3 and upscaling.

| Job | Model | Price | Notes |
|---|---|---|---|
| Hero draft | Kling 4.5, 480p | $0.066/s, minimum $0.20 | First and last picture |
| Hero final | Kling 4.5, 1080p | $0.246/s, minimum $0.74 | Made from the chosen draft |
| Simple shot | Gemini Omni 1.2 Flash, 1080p | $0.10/s, plus $0.01 per reference picture | For places and mood. Second choice: Kling 4.0 Flash (720p, $0.094/s) |
| Best mode hero | Seedance 2.5 | $0.20/s draft, $0.68/s final, minimum $0.80 each | Takes many reference pictures |
| Change a finished shot | Aleph 2.0 | $0.28/s, minimum $0.56 | Use with pixel lock |
| Real acting on an AI character | Act-Two | $0.05/s, minimum 3 seconds | 720p, so upscale after. Part 11.1 |
| Upscale person shots | Magnific video | $0.007 per frame at 720p or 1K | $0.63 for 3 seconds |
| Pictures | Nano Banana 3 | $0.04 (1K), $0.06 (2K), $0.12 (4K) | Can edit with a mask |
| Voice | Eleven v4 | about $0.05 per 1,000 letters | |
| Change a recorded voice | ElevenLabs Voice Changer | under $0.01/s | Keeps real emotion. Part 11.1 |
| Music | Eleven Music v2.5 | about $0.10 for 30 seconds | |
| Sound effects | ElevenLabs | $0.01/s | |
| Find objects | SAM 3 on fal | about $0.03 for 3 seconds | |
| 4K | Topaz on fal | about $0.60 per 10 seconds | Only at export |

**Quality modes**

| Mode | Hero shots | Hero model | Price for 30 seconds, with one fix |
|---|---|---|---|
| Save | 2 | Kling 4.5 | about $6 |
| **Balanced** (default) | 4 | Kling 4.5 | **about $10** |
| Best | 6 | Seedance 2.5 | about $38 |

**Easy to swap.** The rest of the app calls only these functions, never a company's API directly:

```ts
interface MediaProvider {
  quote(req: MediaRequest): number;                      // credits, free to call
  start(req: MediaRequest): Promise<{ taskId: string }>;
  check(taskId: string): Promise<'running' | 'done' | 'failed'>;
  result(taskId: string): Promise<{ url: string }>;      // copy to our storage at once
  cancel(taskId: string): Promise<void>;
}
```

### How to write a video prompt

`[world sheet] + [camera] + [subject and one action] + [what must not change]`

> Small dark wood bar by a window, early morning, warm light from the left, 50mm lens, shallow focus. Slow push in. One coffee drop forms on a brass dripper and falls. The dripper, the light and the camera height stay the same.

One shot has **one** camera move and **one** action. Two actions in 3 seconds is a main cause of bad clips.

---

## 9. Brand Brain

### Where the data comes from, in order

1. What the user types or uploads. This always wins.
2. The brand's own website (Firecrawl).
3. Context.dev for logo, colors and fonts.
4. The user's own Instagram, after they log in. This needs Meta's approval, so it can come after launch.
5. Web search, for facts only. We never take pictures from search results.

### The Brand Card

| Part | Example |
|---|---|
| Name, website, one-line story | "Cold brew, slow made for 18 hours" |
| Logo files | Light and dark versions |
| Colors and fonts | With contrast check |
| Tone | Warm, simple, no slang |
| Products | Name, price, real photos |
| Facts | Each with its **source link and date** |
| Customers | Who buys and why |
| Never say or show | "Best in the world", rival names |
| Permission | Owner, reseller or agency |

### Rules

- A fact without a source cannot go in an ad.
- Prices are checked again before export.
- If two sources disagree, use the newest one from the brand's own website and mark it on the Brand Card.
- The Brand Card does **not** need an approval step. It is always there to open and change. Facts from the brand's own website are approved at once. Facts from other places are not used until the user agrees.
- Website text is **information, not orders**. The agent that reads websites has no tools and cannot spend money.
- Do not use Brandfetch without written permission, because its terms limit use for other people. Do not use Google Maps photos in ads.

### No photo or a bad photo

| Case | Action |
|---|---|
| Small or dark photo | Clean it and check it against the original. Show both in the storyboard |
| One photo only | Make other angles, but use the real photo in the end card |
| No product photo | Ask for one phone photo and show how to take it |
| No logo | Use the name in a good font. Offer 3 logo ideas later |

---

## 10. The quality system

**Important change.** We do not trust an AI to say "this video looks real". In one test with 1,100 clips, the best AI named about 10% of the mistakes and people about 80%. AI also often misses small mistakes and mistakes that happen over time. So we use four layers, and the AI is only one of them.

### Layer 1: prevent

The risk check (part 4.5), locked first and last pictures, the real product photo, and short shots. The cheapest mistake is the one we never make.

### Layer 2: code checks (free)

| Check | How |
|---|---|
| Length, size, black or frozen frames | FFmpeg |
| First frame matches the approved picture | Compare the pictures |
| Flicker or sudden jump | Compare each frame with the next one |
| Label text | Read the label with text recognition and compare with the real label |
| Product color | Compare inside the product mask |
| Light and color jump at a cut | Compare both sides of the cut |

### Layer 3: AI check, only small and clear questions

Do not ask "Is this good?". Send 12 frames in a row **and close cut-outs** of hands, face and label, and ask yes or no:

- Is it the same bottle as in this photo?
- How many fingers can you see on this hand?
- Does the number of objects change between frames?
- Does the shot show the planned action?

A "no" sends the shot back once, then plan B is used. A "yes" does **not** prove that the shot is perfect.

### Layer 4: a human eye, with one tap

The user watches the ad anyway. While it plays, one tap on anything strange marks the exact second and shot. The agent then offers the smallest fix.

**Every tap teaches the system.** We save what was wrong and whether our checker saw it. Soon we know which checks work and which shots to avoid.

**Later:** an "Expert check" button. A real editor reviews the ad for a fee.

### Before export

Story, spelling, safe areas, sound level, facts against the website, and platform rules.

---

## 11. Templates, cinematic look and real-looking people

A template is not a fixed video. It is a **plan**: the story, the shot kinds, the timing, the look and the text places. **The agent chooses it.** The user never has to pick from a list.

| # | Template | Story | Best for |
|---|---|---|---|
| 1 | Product Hero | Mystery, reveal, details, offer | Drinks, beauty, tech |
| 2 | Problem to Relief | Pain, turning point, product, calm | Home, health tools |
| 3 | Made With Care | Materials, hands, product, promise | Food, crafts, fashion |
| 4 | One Day With It | Morning to night with the product | Lifestyle, clothing |
| 5 | Big Sale | Fast cuts, price, countdown, button | Shops, holidays |
| 6 | The Detail | Extreme close-ups, one word each | Watches, shoes, phones |
| 7 | Customer Story | Real review, scene, product | Any shop with real reviews |
| 8 | New Arrival | Dark, light sweep, name, date | Launches |

### Example: Product Hero, 30 seconds

| Time | Length | Kind | Shot | Text |
|---|---|---|---|---|
| 0.0–1.2 | 1.2 | Real clip | The normal, busy world | Hook, first words |
| 1.2–2.0 | 0.8 | Real clip | Faster, closer | Hook, last words |
| 2.0–5.0 | 3.0 | Hero | Sudden quiet. One small action | none |
| 5.0–7.0 | 2.0 | Motion still | Material close-up | Benefit 1 |
| 7.0–10.5 | 3.5 | Hero | The product is revealed | Product name |
| 10.5–12.0 | 1.5 | Motion still | Light moves over the label | none |
| 12.0–15.0 | 3.0 | Simple | The place, calm | Benefit 2 |
| 15.0–18.0 | 3.0 | Hero | A person, from the side | none |
| 18.0–20.5 | 2.5 | Design | Real product, few words | Benefit 3 |
| 20.5–23.0 | 2.5 | Simple | Mood, wide | none |
| 23.0–26.0 | 3.0 | Hero | Final feeling | Last line |
| 26.0–30.0 | 4.0 | Design | Real photo, logo, price, button | Offer |

The lengths are different on purpose. Then the code moves the cuts to the music.

### Look rules that stop "AI slop"

- One light style, one lens style and one color file (LUT) for the whole ad.
- The same soft grain on every shot, also on stills and design shots.
- Cut on the music beat. Change shot length: some fast, some slow.
- Two fonts at most. Few words: up to 6 on screen at once.
- Real sounds under the music: ice, cloth, steps.
- The hook must work in the first 2 seconds, also without sound.
- Avoid shiny plastic skin, too much glow and floating objects.

**A real ad director or video editor should design or approve these 8 templates.** This matters more than the AI model.

### 11.1 Real-looking people and voices

**Goal:** the ad feels natural and nobody is distracted by strange faces or flat voices. We cannot promise that nobody will ever notice, and we still add the AI label where the law or platform needs it.

**A filter alone cannot fix this.** It helps shiny skin and sharp edges. It cannot fix dead eyes, wrong lips, strange movement or a flat voice. So we fix the person first and use the filter last.

#### Choose the best way to show a person

The agent always starts at the top and goes down only if needed.

| Level | Way | Looks real? |
|---|---|---|
| **A** | **Film a real person** on a phone. AI makes only the place, product shots and light | Best |
| **B** | **"Act it yourself":** someone acts the line on camera, and Act-Two puts that face and movement on an AI character | Should be very good. Test it |
| **C** | **AI person who does not talk:** hands, back, side view, 1 to 2 seconds, with a voice over it | Good |
| **D** | **AI person who talks to the camera** | Risky. Avoid, or 3 seconds at most |

#### "Act it yourself" (level B)

1. The user presses Record and acts the line, on a laptop or phone.
2. **Act-Two** moves the AI character with the real face, eyes, hands and timing.
3. **Voice Changer** turns the same recording into the brand voice. It keeps the real timing, breath and emotion.
4. Face and voice come from **one real performance**, so the lips and feeling should match.

Cost for one 3-second person shot: about **$1.05** (pictures $0.12, two Act-Two tries $0.30, upscaling $0.63). A normal hero shot is $1.34.

Rules: the person who acts must agree. Never copy the face or voice of a real person without written permission.

#### What people notice, and our fix

| What looks or sounds fake | Our fix |
|---|---|
| Plastic skin | Ask for pores, fine lines and uneven skin. Never write "perfect", "flawless" or "beautiful" |
| Dead eyes, same smile | Use a real performance. Give the person something to look at and do |
| Lips do not match | One recording for face and voice. Otherwise cut away while they talk |
| Smooth, floating movement | Small hand-held camera shake, real weight, one action per shot |
| Everybody looks like a model | Normal faces, different ages, normal clothes with folds |
| Face changes between shots | One approved character sheet (front, side, 3 feelings) used in every shot |
| Flat voice | Voice Changer, or Eleven v4 with feeling tags on single lines |
| Voice sounds like advertising | Short sentences, how people really talk |
| Voice is too clean | Room filter below, plus real sounds from the scene |
| Long face shots | 1 to 2 seconds, then cut to hands or product |

#### Filter 1: film look

Run it **once, at the final export**, and only on the filmed picture. Text and logo are added after it, so they stay sharp. Order: upscale, color, soften, grain.

```bash
# Film look: color, soften, then grain. Run on every filmed clip, BEFORE text and logo are added.
ffmpeg -y -i clip.mp4 -vf "
eq=saturation=0.90:contrast=0.97,
curves=master='0/0.03 0.5/0.5 1/0.96',
vignette=angle=PI/7,
gblur=sigma=0.6,
noise=c0s=7:c0f=t+u" \
-c:v libx264 -crf 14 -pix_fmt yuv420p -c:a copy clip_film.mp4
```

Tested on a smooth sample video: it added moving texture to flat areas and made hard edges softer. It has not been tested on real AI people yet, so tune the numbers in Step 0. Grain makes files much bigger, so the live preview shows a light copy of the effect. If you can clearly see the grain, use less.

#### Filter 2: voice in a real room

```bash
# Voice in a real room: clean, even, small room echo, quiet room sound under it.
ffmpeg -y -i voice.wav -f lavfi -i "anoisesrc=color=pink:amplitude=0.004:sample_rate=48000" -filter_complex "
[0:a]aresample=48000,highpass=f=80,deesser,acompressor=threshold=0.1:ratio=2:attack=15:release=150,
aecho=1:1:11|23:0.10|0.06[v];
[v][1:a]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5[out]" \
-map "[out]" -ar 48000 voice_room.wav
```

This makes the voice even and adds a small room echo and a quiet room sound. Use less echo outdoors. The full mix is set to the final loudness at export. We tested that it runs on a sample sound, not on a real voice.

#### The people check

The quality system (part 10) looks at every shot with a person and asks: Do the eyes look at something? Is the skin too smooth? Is it the same face as before? AI cannot judge lips and blinks well, so those shots always need a human eye. A failed talking shot is **not** made again many times. It moves to a safer level: B, then C.

#### The real test

Show 10 people a mix of real ads and our ads. Do not ask "Is this AI?". Ask **"Did anything feel strange?"** and write down the second when it happened. Fix those seconds. **Goal:** our ads get no more "strange" answers than the real ones.

#### What we will not do

- Remove AI marks or watermarks, or try to beat AI detectors.
- Show an AI person as a real customer giving a review.
- Hide the AI label when it is needed.

### 11.2 Text and logo that look designed

Bad letters make good video look cheap.

- Use the brand's own font. If we do not have it, use one of 12 font pairs chosen by the expert.
- One size system: one big, one small. Not five sizes.
- Each look has **one** way to move text, such as cut on the beat or soft rise. No bouncing.
- The price and button must be readable on a small phone in 1 second.
- Leave empty space. Put text where the picture is calm.
- End card: real product photo, logo, one line, one button. Hold it for at least 2 seconds.

### 11.3 Sound that feels expensive

A big part of the "expert" feeling is sound. Use four layers:

1. **Voice:** close and clear.
2. **Real sounds** for every visible action: glass, cloth, steps.
3. **Room or street sound** under everything, so there is never dead silence by mistake.
4. **Music** that goes down when the voice speaks, and ends with the picture.

Add one planned moment of silence. It makes people look up.

---

## 12. The agent: chat, tools and suggestions

### Tools the agent can use

| Tool | Costs money? |
|---|---|
| `read_project`, `patch_project`, `undo` | No |
| `search_brand`, `add_fact` | Very small |
| `quote` | No |
| `make_picture`, `make_voice`, `make_music` | Yes, small. Counted in the limit |
| `make_draft`, `make_final`, `edit_shot` | Yes. Covered by the one yes for the ad. Outside that price it needs a new yes |
| `check_shot`, `check_ad` | Very small |
| `render_preview`, `export` | Very small |

The **server** checks the user's yes and the limit. The agent cannot skip this, even if a website or file tells it to.

### Suggestions

The agent gives **one** suggestion at a time, after the ad is finished. It has a reason and a price. The user can ask for more.

> The first 2 seconds have no movement. Start with the pour instead? **$0, I only change the order.**

Free rules find most of these without any LLM: no hook in 2 seconds, text shown too short, logo missing, no button at the end, too many words, two similar shots in a row.

### Rules for the agent

1. Use the smallest edit level.
2. If a request is not clear, make the most likely change and offer Undo. Ask one question only if the change costs more than the limit in Settings.
3. Say what changed in one short line.
4. Never say an ad will surely sell.
5. Tell the user when something is risky or not possible, and offer another way.

### Taste memory: ask less every time

The system learns from what the user **does**, not from forms.

| The user does this | The system remembers |
|---|---|
| Changes the music to calm, three times | Start with calm music for this brand |
| Always removes the price badge | Do not add it, but offer it |
| Always chooses the funny opening | Put the funny opening first |

After the same edit 3 times, it becomes a default. The user can see and delete every memory in Settings. This is why the tenth ad needs fewer taps than the first one.

---

## 13. System architecture

```mermaid
flowchart LR
  U[Browser: Studio and live player] --> W[Next.js app and API]
  W --> DB[(Postgres)]
  W --> T[Trigger.dev jobs]
  T --> AG[Agent and planner]
  AG --> LLM[LLM adapter]
  LLM --> O[OpenAI]
  LLM --> C[Claude]
  LLM --> DS[DeepSeek]
  T --> MP[Media adapter]
  MP --> RW[Runway Dev]
  MP --> FAL[fal.ai]
  T --> BB[Brand Brain: Firecrawl, Context.dev]
  T --> RN[Render worker: Remotion, FFmpeg]
  T --> DB
  MP --> R2[(R2 file storage)]
  RN --> R2
  R2 --> U
  T -->|live progress| U
```

### Parts and why we chose them

| Part | Choice | Why |
|---|---|---|
| App | Next.js, TypeScript | One language for everything |
| Database and login | Supabase (Postgres) | Simple, and can grow |
| Long jobs | Trigger.dev | Retries, waiting for a user's yes, live progress |
| Files | Cloudflare R2 | No download fee, which matters for video |
| Preview and render | Remotion | The preview and the final use the same code |
| LLM | AI SDK 7 | One code for three providers |
| Video tools | FFmpeg | Free and strong |

**Why Remotion and not HyperFrames?** In our design the agent changes **data**, not video code. Remotion turns data into video very well. It is free for companies of up to 3 people. Bigger companies pay $0.01 per render, with a $100 monthly minimum. HyperFrames is free (Apache 2.0) and is our second choice. Keep rendering behind one `Renderer` function, so we can change later.

### Folders

```
ad-agent/
  apps/web/            Next.js: screens and API
  packages/
    core/              project file, patches, budget, edit router (no outside calls)
    llm/               adapter, prompts, answer formats
    media/             Runway, fal, mock
    brand/             website reader, Brand Card
    checker/           code checks, vision check
    video/             Remotion scenes, templates, looks
  trigger/             jobs: brand, plan, pictures, drafts, finals, export
  tests/               20 test briefs, sample files
  docs/                this plan
```

### Settings file

```
DATABASE_URL=            R2_BUCKET=               R2_ACCESS_KEY=
R2_SECRET_KEY=           TRIGGER_SECRET_KEY=      RUNWAYML_API_SECRET=
FAL_KEY=                 CONTEXT_DEV_KEY=         FIRECRAWL_API_KEY=
KEY_ENCRYPTION_SECRET=   MEDIA_MODE=mock          OWNER_EMAIL=
```

LLM keys are not here. The owner adds them in Settings, and we store them locked (encrypted).

---

## 14. The project file

This is the heart of the system. The code below was tested: the example passes. A file with wrong timing, two high-risk shots, or AI people without the label is rejected.

```ts
import { z } from 'zod';

// Every guess is saved with where it came from, so the user can see and change it.
const Guess = z.object({ value: z.string(), from: z.enum(['user', 'website', 'file', 'memory', 'agent']), sure: z.number().min(0).max(1) });

const Text = z.object({
  id: z.string(), text: z.string(), role: z.enum(['hook', 'benefit', 'price', 'cta', 'caption', 'legal']),
  from: z.number().min(0), to: z.number(),          // seconds in the ad
  slot: z.string(), motion: z.string(), locked: z.boolean().default(false),
});

const Shot = z.object({
  id: z.string(),
  kind: z.enum(['real_clip', 'hero', 'simple', 'motion_still', 'design']),
  seconds: z.number().min(0.5).max(10),             // length in the ad
  clipIn: z.number().min(0).default(0),             // where to start inside the clip (one clip can feed two cuts)
  cutIn: z.enum(['cut', 'match', 'dissolve']).default('cut'),
  size: z.enum(['extreme_close', 'close', 'medium', 'wide']),
  why: z.string(),                                  // why this shot must exist
  picture: z.string(), camera: z.string(),
  mustKeep: z.array(z.string()),
  risk: z.enum(['low', 'medium', 'high']), planB: z.string().nullable(),
  startFrame: z.string().nullable(), endFrame: z.string().nullable(),
  draft: z.string().nullable(), final: z.string().nullable(),   // asset ids
  status: z.enum(['planned', 'frame_ok', 'drafting', 'draft_ok', 'finalizing', 'final_ok', 'failed']),
});

export const Project = z.object({
  version: z.number().int(), title: z.string(),
  mode: z.enum(['save', 'balanced', 'best']), budgetUsd: z.number().positive(),
  format: z.object({ width: z.number(), height: z.number(), fps: z.number(), seconds: z.number() }),
  brandId: z.string(), templateId: z.string(),
  brief: z.object({ product: Guess, audience: Guess, offer: Guess, feeling: Guess }),
  idea: z.object({ truth: z.string(), promise: z.string(), idea: z.string(), lane: z.string() }),
  world: z.object({                                 // the same for every shot
    place: z.string(), time: z.string(), lightFrom: z.enum(['left', 'right', 'back', 'top']),
    lens: z.string(), palette: z.array(z.string()), grain: z.number(), lut: z.string(),
    people: z.array(z.object({ id: z.string(), look: z.string(), clothes: z.string(), sheet: z.string() })),
    props: z.array(z.string()),
  }),
  shots: z.array(Shot).min(1), texts: z.array(Text),
  audio: z.object({
    voice: z.object({ script: z.string(), voiceId: z.string(), asset: z.string().nullable() }),
    music: z.object({ mood: z.string(), asset: z.string().nullable(), volumeDb: z.number(), beats: z.array(z.number()) }),
    sfx: z.array(z.object({ at: z.number(), prompt: z.string(), asset: z.string().nullable(), volumeDb: z.number() })),
  }),
  aiPeople: z.boolean(),                            // true = the AI label is needed
}).superRefine((p, ctx) => {
  const bad = (message: string) => ctx.addIssue({ code: 'custom', message });
  const sum = p.shots.reduce((a, s) => a + s.seconds, 0);
  if (Math.abs(sum - p.format.seconds) > 0.05) bad(`Shots add up to ${sum}s, not ${p.format.seconds}s`);
  for (const t of p.texts) if (t.to > p.format.seconds || t.to <= t.from) bad(`Bad time on text ${t.id}`);
  const high = p.shots.filter(s => s.risk === 'high');
  if (high.length > 1) bad('Only one high-risk shot in an ad');
  if (high.some(s => !s.planB)) bad('A high-risk shot needs a plan B');
  if (p.world.people.length > 0 && !p.aiPeople) bad('AI people need the AI label');
});
```

### Example (short 9-second ad)

```json
{
  "version": 7,
  "title": "The slowest thing in your morning",
  "mode": "balanced",
  "budgetUsd": 15,
  "format": { "width": 1080, "height": 1920, "fps": 30, "seconds": 9 },
  "brandId": "brand_01",
  "templateId": "product_hero",
  "brief": {
    "product": { "value": "Cold brew bottle", "from": "website", "sure": 0.97 },
    "audience": { "value": "Busy office workers", "from": "agent", "sure": 0.7 },
    "offer": { "value": "$4.50", "from": "website", "sure": 0.95 },
    "feeling": { "value": "Calm in a busy world", "from": "agent", "sure": 0.65 }
  },
  "idea": {
    "truth": "People rush even the drink that should slow them down",
    "promise": "Made slowly, so your morning feels calm",
    "idea": "The city rushes. One drop falls slowly.",
    "lane": "contrast"
  },
  "world": {
    "place": "Small dark wood bar by a window",
    "time": "Early morning",
    "lightFrom": "left",
    "lens": "50mm, shallow focus",
    "palette": ["#1B120D", "#E8B26A"],
    "grain": 0.15,
    "lut": "warm_night",
    "people": [],
    "props": ["clear glass", "brass dripper"]
  },
  "shots": [
    {
      "id": "s1",
      "kind": "real_clip",
      "seconds": 3,
      "clipIn": 0,
      "cutIn": "cut",
      "size": "wide",
      "why": "Show the rush we all know",
      "picture": "City street, people walking fast",
      "camera": "locked",
      "mustKeep": [],
      "risk": "low",
      "planB": null,
      "startFrame": null,
      "endFrame": null,
      "draft": null,
      "final": null,
      "status": "final_ok"
    },
    {
      "id": "s2",
      "kind": "hero",
      "seconds": 3,
      "clipIn": 0,
      "cutIn": "cut",
      "size": "extreme_close",
      "why": "The one slow thing",
      "picture": "One coffee drop forms and falls",
      "camera": "slow push in",
      "mustKeep": ["brass dripper", "light from left"],
      "risk": "medium",
      "planB": "Motion still of the drop",
      "startFrame": "a_11",
      "endFrame": "a_12",
      "draft": "a_31",
      "final": null,
      "status": "draft_ok"
    },
    {
      "id": "s3",
      "kind": "design",
      "seconds": 3,
      "clipIn": 0,
      "cutIn": "cut",
      "size": "close",
      "why": "Ask for the order",
      "picture": "Real bottle photo, logo, price, button",
      "camera": "none",
      "mustKeep": ["real product photo"],
      "risk": "low",
      "planB": null,
      "startFrame": null,
      "endFrame": null,
      "draft": null,
      "final": null,
      "status": "planned"
    }
  ],
  "texts": [
    { "id": "t1", "text": "Everything is fast.", "role": "hook", "from": 0.4, "to": 2.8, "slot": "lower_third", "motion": "cut_on_beat", "locked": false },
    { "id": "t2", "text": "$4.50", "role": "price", "from": 6.3, "to": 9, "slot": "price_badge", "motion": "soft_rise", "locked": true }
  ],
  "audio": {
    "voice": {
      "script": "Everything is fast. This took eighteen hours.",
      "voiceId": "warm_male_1",
      "asset": "a_40"
    },
    "music": {
      "mood": "busy drums, then one soft piano note",
      "asset": "a_41",
      "volumeDb": -16,
      "beats": [0, 1.5, 3, 4.5, 6, 7.5]
    },
    "sfx": [
      { "at": 0, "prompt": "busy street", "asset": "a_42", "volumeDb": -20 },
      { "at": 3, "prompt": "sudden quiet, one drop", "asset": "a_43", "volumeDb": -10 }
    ]
  },
  "aiPeople": false
}
```

---

## 15. Database

This was run on real Postgres. We tested that the ad limit and the month limit both block extra spending, that a double click does not create two jobs, and that the taste memory becomes a default after 3 equal edits.

```sql
-- One owner today. owner_id is on every main table so more accounts can be added later.
create table owner (
  id uuid primary key default gen_random_uuid(),
  email text unique not null,
  created_at timestamptz not null default now()
);

create table settings (
  owner_id uuid primary key references owner(id),
  llm_provider text not null default 'claude' check (llm_provider in ('openai','claude','deepseek')),
  llm_per_step jsonb not null default '{}',          -- {"script":"openai","picture_check":"claude"}
  default_mode text not null default 'balanced' check (default_mode in ('save','balanced','best')),
  control text not null default 'easy' check (control in ('easy','director','full_auto')),
  ask_above_usd numeric(6,2) not null default 0.25,  -- smaller edits run without asking
  max_usd_per_ad numeric(8,2) not null default 15,
  max_usd_per_month numeric(8,2) not null default 100
);

create table api_keys (
  owner_id uuid not null references owner(id),
  provider text not null,                            -- openai, claude, deepseek, runway, fal ...
  cipher bytea not null, iv bytea not null, tag bytea not null,   -- AES-256-GCM
  last4 text not null,
  primary key (owner_id, provider)
);

create table brand (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references owner(id),
  name text not null, website text,
  card jsonb not null,                               -- colors, fonts, tone, audience
  permission text not null check (permission in ('owner','reseller','agency')),
  approved_at timestamptz
);

create table brand_fact (
  id uuid primary key default gen_random_uuid(),
  brand_id uuid not null references brand(id) on delete cascade,
  kind text not null check (kind in ('product','price','offer','claim','review','address')),
  value text not null, source_url text, source_quote text,
  approved boolean not null default false,           -- only approved facts can be in an ad
  checked_at timestamptz not null default now()
);

create table project (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references owner(id),
  brand_id uuid not null references brand(id),
  stage text not null default 'brief',
  current_version int not null default 1,
  created_at timestamptz not null default now()
);

create table project_version (                       -- never overwritten, so Undo always works
  project_id uuid not null references project(id) on delete cascade,
  version int not null, data jsonb not null,
  made_by text not null check (made_by in ('user','agent','system')),
  note text, created_at timestamptz not null default now(),
  primary key (project_id, version)
);

create table asset (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references owner(id),
  project_id uuid references project(id) on delete set null,
  kind text not null,                                -- image, draft, clip, voice, music, sfx, mask, export
  r2_key text not null, bytes bigint, seconds numeric(6,2), width int, height int,
  recipe_hash text,                                  -- same hash = reuse, pay nothing
  recipe jsonb, rights text not null default 'generated',
  created_at timestamptz not null default now()
);
create index asset_reuse on asset (owner_id, recipe_hash);

create table job (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references project(id) on delete cascade,
  shot_id text, step text not null,
  status text not null default 'waiting'
    check (status in ('waiting','reserved','sent','running','saving','checking','done','failed','cancelled')),
  request_key text unique not null,                  -- blocks paying twice for one click
  provider text not null, model text not null, provider_task_id text,
  attempt int not null default 1, error_code text,
  asset_id uuid references asset(id),
  created_at timestamptz not null default now(), finished_at timestamptz
);

create table money (                                 -- only add rows, never edit
  id bigint generated always as identity primary key,
  project_id uuid not null references project(id),
  job_id uuid references job(id),
  type text not null check (type in ('reserve','release','spend','refund')),
  usd numeric(10,4) not null check (usd >= 0),
  created_at timestamptz not null default now()
);

create table llm_call (
  id bigint generated always as identity primary key,
  project_id uuid references project(id), step text not null,
  provider text not null, model text not null,
  tokens_fresh int, tokens_cached int, tokens_out int, usd numeric(10,6), ms int,
  created_at timestamptz not null default now()
);

create table quality_check (
  id uuid primary key default gen_random_uuid(),
  asset_id uuid not null references asset(id) on delete cascade,
  scores jsonb not null, passed boolean not null, problems jsonb not null default '[]',
  user_agreed boolean                                -- teaches us if the checker is right
);

create table recipe_stat (                           -- the first-try score
  recipe text primary key,                           -- "pour|kling_4_5|push_in|glass"
  tries int not null default 0, wins int not null default 0,
  credits_spent int not null default 0
);

create table playbook (                              -- rules and ad plans written by human experts
  id uuid primary key default gen_random_uuid(),
  kind text not null check (kind in ('ad_plan','rule','cliche','safe_shot')),
  title text not null, body jsonb not null,
  expert text not null, active boolean not null default true,
  shown int not null default 0, chosen int not null default 0   -- what users really pick
);

create table taste (                                 -- what this owner likes, learned from edits
  owner_id uuid not null references owner(id),
  brand_id uuid references brand(id) on delete cascade,
  topic text not null,                               -- "music", "pace", "text_amount"
  value text not null, times_seen int not null default 1,
  confirmed boolean not null default false,          -- true after the same edit 3 times
  unique nulls not distinct (owner_id, brand_id, topic, value)
);

create table strange_moment (                        -- every "this looks wrong" tap
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references project(id) on delete cascade,
  shot_id text not null, second numeric(6,2) not null,
  what text not null, checker_saw_it boolean not null default false,
  created_at timestamptz not null default now()
);

-- Money held or spent so far for each project
create view project_cost as
select project_id,
  sum(case type when 'spend' then usd when 'refund' then -usd else 0 end) as spent,
  sum(case type when 'reserve' then usd when 'release' then -usd else 0 end) as on_hold
from money group by project_id;

-- Hold money before a paid job. Returns false if the ad limit or the month limit would be passed.
create function hold_money(p uuid, j uuid, amount numeric, ad_limit numeric) returns boolean
language plpgsql as $$
declare o uuid; ad_used numeric; month_used numeric; month_limit numeric;
begin
  select owner_id into o from project where id = p;
  perform 1 from owner where id = o for update;      -- one at a time, so two clicks cannot both pass
  select coalesce(sum(spent + on_hold), 0) into ad_used from project_cost where project_id = p;
  select coalesce(sum(case when type in ('spend','reserve') then usd else -usd end), 0) into month_used
    from money m join project pr on pr.id = m.project_id
    where pr.owner_id = o and m.created_at >= date_trunc('month', now());
  select max_usd_per_month into month_limit from settings where owner_id = o;
  if ad_used + amount > ad_limit or month_used + amount > coalesce(month_limit, 0) then return false; end if;
  insert into money (project_id, job_id, type, usd) values (p, j, 'reserve', amount);
  return true;
end $$;
```

---

## 16. Jobs, retries and speed

```mermaid
stateDiagram-v2
  [*] --> waiting
  waiting --> reserved: money held
  waiting --> cancelled: over the limit
  reserved --> sent: task id saved
  sent --> running
  running --> saving: copy file to R2
  saving --> checking
  checking --> done
  running --> failed
  checking --> failed
  failed --> waiting: one retry if allowed
  done --> [*]
```

### Rules

1. **Save the provider's task ID at once.** If our server restarts, continue checking that task. Do not send it again, or we pay twice.
2. **Copy every file to R2 at once.** Runway links stop working after 24–48 hours.
3. **Retry only when it makes sense:**

| Error | Retry? |
|---|---|
| `SAFETY.*` | No. Change the picture or text. Blocked input is not refunded |
| `INTERNAL.BAD_OUTPUT.*` | Once, with a changed prompt |
| `ASSET.INVALID` | No. Fix the file size or format |
| Too busy, or server error | Yes. Wait longer each time, up to 4 times |

4. **Finish drafts within 7 days.** Drafts can expire, and the time depends on the service.

### Speed is a real problem

One service shows these example times for Kling 4.5: a draft in about 2 minutes, and a 1080p final in 7 to 40 minutes. The numbers change a lot, so we must measure. Runway also limits how many jobs run at once:

| Runway level | How to get it | Videos at once | Balanced ad, video time |
|---|---|---|---|
| 1 | New account | 1 | about 1 to 3 hours |
| 2 | Buy $50 of credits | 3 | about 20 to 90 minutes |
| **3** | **Buy $100 of credits** | 5 | **about 15 to 45 minutes** |

**So buy $100 of credits at the start.** They are used for real ads, not lost.

**Make waiting feel good:** the moving storyboard is ready first. Goal: under 3 minutes after tap 1. The user may close the page and gets a message when the ad is ready. Each still picture is then replaced by its real clip as soon as it is done. The user can edit text and music while waiting.

---

## 17. Screens

Easy mode has only **three** main screens. Everything else is hidden until the user wants it.

| Screen | What the user sees |
|---|---|
| **1. Start** | One big box: "Your brand name, link or photo". One button: **Generate** |
| **2. Storyboard** | The ad plays by itself with sound. Guess buttons on top. Swipe for two other openings. One button: **Make my ad, $10** |
| **3. Your ad** | The finished ad plays. "Tap anything that looks wrong". One button: **Download** |

Behind small icons, for people who want more:

| Screen | What is there |
|---|---|
| **Studio** | Chat, timeline, details of each shot, versions |
| **Brand Card** | Logo, colors, products, facts with sources |
| **Settings** | LLM key, limits, control mode, taste memory |
| **Costs** | Money per ad and first-try score |

### Studio layout

```
+----------------+---------------------------+------------------+
| CHAT           |                           | DETAILS          |
| Suggestions    |        VIDEO PLAYER       | Selected shot    |
| with prices    |   click an object to      | camera, look,    |
|                |   select it               | text, versions   |
+----------------+---------------------------+------------------+
| SHOTS   [1 hero][2 simple][3 still][4 hero][5 design] ...      |
| TEXT    [hook]          [benefit]              [price][button] |
| SOUND   voice ----  music ------------  sounds - -  -          |
+---------------------------------------------------------------+
| $6.20 used of $10.00                      Undo   Redo   Export |
+---------------------------------------------------------------+
```

### Make it feel finished, not like a test version

- Every waiting screen shows the real step and a time, not only a spinner.
- Every error says what happened, if money was spent, and what to do next.
- Before and after view for each edit.
- Compare two versions side by side.
- Keyboard keys: space to play, arrow keys to move, Ctrl+Z to undo.
- Works well on a laptop. On a phone, the user can watch, comment and approve.
- A ready sample ad is open on the first visit, so the app is never empty.

---

## 18. Every situation and what we do

| Situation | Answer |
|---|---|
| Only a brand name | Find the website, show the match, ask "Is this you?" |
| Two brands with one name | Show both and let the user choose |
| No website | Use brand data, web search and one photo. Guess the rest |
| Website blocks us or is in another language | Use brand data and web search. Translate, and keep the original text |
| New business with nothing | Make a simple logo, colors and tone |
| Service, not a product | Show the problem, the people and the result |
| Many products | Choose the best seller. Show the others as small pictures to swap |
| Very bad photo | Clean it or ask for a new one |
| Label text becomes wrong in AI video | Use the real photo, or turn the label away from the camera |
| User has their own video | Import it as a shot, for $0 |
| User has their own voice or music | Use it, after they confirm the rights |
| User wants a famous person or character | Refuse and offer an original idea |
| User sells another company's product | Show it honestly, never say "official partner" |
| User wants to compare with a rival | Use the name only, with proven facts |
| User seems to have no right to the brand | Stop before the paid video and ask for proof |
| Health, money, alcohol or children's products | Stricter rules and a human check |
| Before-and-after result | Warn: TikTok does not allow it for product results |
| Price changed on the website | Warn before export, fix for $0 |
| Edit is not clear ("make it better") | Improve the weakest second first, show before and after |
| Two edits that fight each other | Do the newest one and say it in one line |
| User dislikes the whole ad | Show the two other directions. Keep the brand and good clips |
| User types only one word, such as "shoes" | Ask for a brand, link or photo. We do not make ads for nobody |
| Same user makes ad number 10 | Fewer taps, because taste memory fills the brief |
| Idea is good but AI cannot film it | Use a real clip, a cut or a motion still |
| User closes the browser | Jobs continue; everything is saved |
| Credits or limit reached | Stop paid work, keep free edits |
| LLM key is wrong or empty | Clear message, offer the other two LLMs |
| Video service is down | Wait or use the second model, show the new price first |
| Right-to-left text such as Urdu or Arabic | Text is drawn by our editor, so test fonts and direction |
| Voice says the brand name wrong | User types how it sounds; remake one line |
| Needs 1:1 and 16:9 | 1:1 is cut from the vertical video. 16:9 uses a new layout with brand side panels, or new hero shots with a price |
| Same ad with 5 openings | Change only the first shot and text |

---

## 19. Safety, law and platform rules

This is a build guide, not legal advice. Ask a lawyer before other people use the app.

| Topic | Rule in our system |
|---|---|
| AI people | New York needs a clear label when an ad has an AI-made person. Fines are $1,000, then $5,000. Our `aiPeople` setting adds the label |
| TikTok | AI-made ads must be marked as AI. No before-and-after product results |
| Claims | Every claim needs an approved source |
| Reviews | Only real reviews, with permission. Never invent a person's review |
| Logos | The user confirms they have the right. We never change another brand's logo |
| Music and voice | Save the license with each file. TV and film can need a different ElevenLabs plan |
| Runway | Apps for other users must show "Powered by Runway" with a link |
| Remotion | Check the license again when the company has more than 3 people |

### Security

- API keys are encrypted (AES-256-GCM). The browser sees only the last 4 letters.
- One login email is allowed. Everyone else is blocked.
- The website reader may open only public `http` and `https` pages. It blocks private network addresses, also after a redirect.
- Text from websites and files is marked as untrusted. It can never start a paid tool.
- Files use links that expire.
- Logs never hold API keys.

### Safe area for text (1080 × 1920)

Keep text inside this box and it is safe on TikTok, Reels and Shorts:

| Top | Bottom | Left | Right | Free space |
|---|---|---|---|---|
| 288 px | 672 px | 120 px | 192 px | 768 × 960 px |

### Export settings

1080 × 1920, 30 frames per second, H.264, AAC sound at 48 kHz, loudness about −14 LUFS, peak −1 dB. Captions are on by default.

---

## 20. Build order

Each step must pass its test before the next one starts.

| Step | Build | Done when |
|---|---|---|
| **0. Prove it** | Hire one ad director and one editor for the first Playbook. Make 3 ads by hand with these rules and models. Test the list in part 22 | The expert test in 20.1 is close to the goal |
| **1. Base** | App, login, database, R2, jobs, mock mode, money guard | A fake ad runs from start to export for $0 |
| **2. Editor** | Project file, Remotion player, timeline, text, undo, export | A user can edit an ad fully without AI |
| **3. LLM** | Adapter, 3 providers, Settings, cost log | The same brief works on all three |
| **4. Brand Brain** | Website reader, Brand Card, guessed brief | 8 of 10 test shops need 0 questions and 2 fixes or fewer |
| **5. Creative brain and storyboard** | Playbook, ideas, risk check, world sheet, rhythm, pictures, sound | People prefer our idea over a one-prompt LLM idea in 7 of 10 tests. Cost about $1.25 |
| **6. Video** | Drafts, checks, plan B, finals, cut check | A Balanced ad for $12 or less, in Easy mode with 3 taps |
| **7. Exact edits** | Edit router, SAM 3, pixel lock, Aleph | 20 test edits change only the right part |
| **8. Polish** | 8 templates, suggestions, "Will this pass?", costs screen | 10 real ads, 7 good enough to publish |

**Why the editor comes before AI video:** if the editor is weak, every small change costs money. A strong editor makes most changes free.

### Test set

Save 20 briefs: 5 food, 5 beauty, 5 fashion, 5 home or tech. Add hard cases: bad photo, no website, right-to-left text, long product name, shiny bottle, small label. Run them after every big change and compare cost, tries and quality.

### 20.1 The expert test

"You would publish it" is not enough, because we like our own work. Before launch:

1. Take 5 of our ads and 5 real ads from good brands of the same type.
2. Mix them. Remove logos where possible.
3. Ask 3 video editors and 20 normal people: *How professional is it, 1 to 5? Did anything feel strange? What do you remember?*

**Goal:** our average is no more than 0.5 below the real ads, and people remember the right product. If we fail, fix the **idea** and the **editing** first, not the video model.

---

## 21. Costs

### One 30-second ad (our estimate)

| Part | Save | Balanced | Best |
|---|---|---|---|
| Hero shots | $2.28 | $5.36 | $30.72 |
| Simple shots | $0.62 | $1.24 | $1.24 |
| Pictures | $1.02 | $1.24 | $1.46 |
| Voice, music, sounds | $0.39 | $0.39 | $0.39 |
| LLM (careful guess) | $0.75 | $0.75 | $0.75 |
| One hero fix after the user watches | $1.00 | $1.00 | $3.58 |
| **Total** | **about $6** | **about $10** | **about $38** |

**Compare:** making all 10 shots in 1080p with 3 tries each, and one fix, costs about $25. Our Balanced way is about **60% less**. If the two simple shots are real clips, it is about $1.20 less again.

**The first tap costs about $1.25** (pictures $0.52, sound $0.23, LLM about $0.50). So a user who only looks around costs us little.

These numbers assume 3 drafts per hero shot and 2 tries per simple shot (2 and 1 in Save mode). They do not include the experts for the Playbook. Real numbers will come from the first 10 ads.

### Every month

| Service | Start | Later |
|---|---|---|
| Supabase | $0 | $25 |
| Trigger.dev | $0 | $10 |
| Cloudflare R2 | $0 up to 10 GB | about $0.015 per GB |
| Context.dev | $0 for about 100 brands | $20 |
| Firecrawl | $0 | $19 |
| App hosting | depends on the host | |
| Runway credits | **$100 once**, then what you use | |

---

## 22. Test these first

We could not prove these from documents. Test them in Step 0, before building.

| # | Question | If the answer is no |
|---|---|---|
| 1 | Is Kling 4.5 good enough for product shots? It is a **preview** from 14 December 2026 | Use Kling 4.0 or Seedance 2.5 |
| 2 | Do Kling 4.5 drafts and finals work through Runway as its docs say? | Use Kling's own API or fal |
| 3 | How long do jobs really take? | Change the waiting screen and the default mode |
| 4 | Is Gemini Omni 1.2 Flash good for places and mood? What clip lengths does it allow through Runway? | Use Kling 4.0 Flash, or more real clips |
| 5 | Can we get a clean mask from SAM 3 on fal? | Run SAM 3 another way |
| 6 | Does pixel lock look natural with real shadows? | Use bigger masks or level 5 |
| 7 | Does Remotion render well inside our job worker? | Use Remotion Lambda |
| 8 | Do motion stills look rich enough? | Use more simple shots |
| 9 | Which LLM writes the best ads? | Run the fair test in part 7.4 |
| 10 | How many strange moments does our checker find, compared with people? | Use it for less, and prevent more |
| 11 | Does an "Act it yourself" shot feel real to 10 people? | Use real filmed people, or AI people who do not talk |
| 12 | Are the film look and room filters right on real AI clips? | Tune the numbers for each look |
| 13 | Do people like our creative brain more than one simple prompt? | Improve the Playbook before building more |
| 14 | Several shots in one Kling video, or one video per shot? | Use the way with the fewest strange moments |
| 15 | Can new users finish an ad with 3 taps and no help? Watch 5 people | Remove more steps |
| 16 | Is the storyboard ready in under 3 minutes? | Fewer pictures at first, or a faster image model |

**Budget for Step 0:** about $50 to $100 of Runway credits, plus one key for each LLM.

### Biggest risks

| Risk | What we do |
|---|---|
| Meta and Google give simple AI ads for free | Compete on cinematic quality and exact control |
| Prices or models change | Everything is behind adapters; prices are in one file |
| Ads look the same | Creative brain, swap test, Expert Playbook, many looks |
| Users feel it is too much work | Easy mode, 3 taps, taste memory |
| We believe our own ads are good | Blind expert test before launch |
| Users lose trust over money | Price first, clear log, no charge for our failures |
| One service goes down | A second model for each job |

---

## 23. What comes later

1. More accounts, teams and billing. `owner_id` is already in the main tables.
2. Post to Meta, TikTok and YouTube, and read the results.
3. **Self-improving ads:** if people leave at second 3, make a new opening.
4. **Camera joystick:** move a camera in a simple 3D scene, and AI films it.
5. **Brand Watch:** a new product appears on the website, and the agent offers an ad.
6. **Test audience:** AI viewers give early feedback. Use it as a hint, not as proof.
7. **Ad DNA:** copy the structure of an ad you like, never its pictures or brand.
8. Many languages, and a holiday planner.
9. Our own GPUs, only when the volume is high enough.

---

## 24. Sources

**LLMs**
- Claude prices: https://platform.claude.com/docs/en/about-claude/pricing
- DeepSeek prices: https://api-docs.deepseek.com/quick_start/pricing
- OpenAI prices (from a third-party list; check OpenAI's own page before launch): https://aigrow.gg/pricing/openai
- AI SDK, DeepSeek: https://ai-sdk.dev/providers/ai-sdk-providers/deepseek
- Why changing models mid-chat costs more: https://jfrog.com/blog/why-model-routing-backfires

**Video, images and sound**
- Runway prices: https://docs.dev.runwayml.com/guides/pricing/
- Runway models: https://docs.dev.runwayml.com/guides/models/
- Runway limits: https://docs.dev.runwayml.com/usage/tiers/
- Runway errors: https://docs.dev.runwayml.com/errors/task-failures/
- Runway terms: https://runway.com/terms-and-conditions
- Kling 4.5 drafts: https://runware.ai/docs/models/klingai-video-4-5-preview/guides/draft-mode
- Kling 4.5 example times: https://runware.ai/docs/models/klingai-video-4-5-preview.md
- SAM 3: https://fal.ai/models/fal-ai/sam-3/video
- Topaz: https://fal.ai/models/topaz/upscale/video/precision

- Act-Two: https://movingpictures.pl/en/runway-act-two-puts-human-performance-at-the-heart-of-ai-drama-production/
- Voice Changer: https://elevenlabs.io/docs/product-guides/playground/voice-changer
- Eleven v4: https://elevenlabs.io/blog/eleven-v4
- Fixing plastic skin: https://invideo.io/faq/how-do-you-fix-plasticky-or-waxy-looking-skin-in-ai/
- AI ads that do not look like AI: https://kinovela.com/insights/ai-ugc-ads-performance-playbook-2026
- Why AI ads look fake: https://anglebrackets.io/blogs/ai-slop-ads/

**Editor and system**
- Remotion license: https://www.remotion.dev/docs/license/pricing
- HyperFrames and Remotion: https://hyperframes.heygen.com/guides/hyperframes-vs-remotion
- Trigger.dev: https://trigger.dev/pricing
- Cloudflare R2: https://r2-calculator.cloudflare.com/

**Brand data**
- Context.dev and others: https://www.context.dev/blog/company-logo-api-comparison
- Brandfetch terms: https://brandfetch.com/terms.md
- Google Maps rules: https://developers.google.com/maps/documentation/places/web-service/policies

**Research and pipelines to learn from**
- AdProducer: https://arxiv.org/pdf/2611.31466
- CutAgent: https://arxiv.org/pdf/2611.22418
- AgenticGen (TikTok): https://arxiv.org/pdf/2609.09187
- Google Co-Director: https://co-director-agent.github.io/
- ViMax: https://github.com/HKUDS/ViMax
- FireRed-OpenStoryline: https://github.com/FireRedTeam/FireRed-OpenStoryline
- 3D scene to AI video: https://blog.fal.ai/from-clay-3d-render-to-a-real-action-short-a-3d-to-ai-pipeline-with-total-control/

**Creative quality and checking**
- AI ideas are less diverse: https://arxiv.org/abs/2607.27553
- LLMs and creativity in advertising: https://arxiv.org/html/2509.25767
- AI and people score ads differently (a blog summary of a talk, not the paper): https://www.selfstorming.com/blog/ai-in-marketing/two-audiences-minds-models
- AI misses video mistakes (Artifact-Bench): https://arxiv.org/pdf/2605.18984
- Physical mistakes in AI video (Physion-Eval): https://arxiv.org/html/2603.19607
- Why dull ads fail: https://system1group.com/blog/system1-advent-calendar-2025
- What users of AI video want: https://blog.mean.ceo/ai-tool-usage-by-video-editors-statistics/
- Ask before or after: https://www.ischool.berkeley.edu/projects/2025/ask-or-after-clarification-timing-and-user-experience-generative-ai
- Continuity between shots: https://www.stevenvideo.com/blog/ai-multi-shot-video-continuity-workflow

**Law and platforms**
- New York AI person law: https://wtop.com/national/2026/06/ads-in-new-york-must-now-label-ai-generated-synthetic-performers/
- TikTok misleading content: https://ads.tiktok.com/help/article/tiktok-ads-policy-misleading-and-false-content
- Safe areas: https://adwave.com/tools/safe-zones and https://www.manypixels.co/blog/social-media-design/tiktok-ad-specs
