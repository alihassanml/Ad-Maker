# AI Video Ad Agent: Full Project Plan

**Version 3. 31 December 2026.** New in 3: **every AI model runs on our own PC.** No paid AI services. The PC and the installed models are listed in `My_Setup.md`.
Status: ready to build. Pictures and the script model are tested on this PC. Video, voice, music and captions still need the tests in part 22.

**How to use this file:** read parts 1 to 4 to understand the system. Give the whole file to your developer or AI coding tool, and build in the order shown in part 20.

## Contents

1. What we are building
2. Ten rules we never break
3. How a user makes an ad
4. The pipeline
5. How the pipeline saves GPU time
6. Exact edits: change one thing only
7. The LLM: Qwen on our PC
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
21. Time and costs
22. Test these first
23. What comes later
24. Sources

---

## Owner's decisions (these win over the rest of this file)

| Topic | Decision |
|---|---|
| Login | None. The app opens directly on the home dashboard |
| Home dashboard | Create box on top, gallery of previous ads below |
| Saving | Every ad is saved in its own folder in `ads` on this PC |
| Colors | White and `#0D1514`. Red only for errors |
| Text sizes | At most 4: 32, 20, 16 and 14 pixels. No decorative dots |
| Database | No Supabase for now. The job queue is one local SQLite file, `data\queue.db`, with the same rules as part 15 |
| Models | One at a time: start, finish, stop, wait until the memory is free, then start the next. Built in `worker` |
| Wan | Off. It runs only when the owner chooses "AI video" for a shot in the editor |
| Pipeline | start, brand, ideas, script, pictures, voice, music, captions, AI video (only if chosen), edit. Only missing parts are made |
| Final editing | FFmpeg instead of Remotion. It is already installed and draws Urdu correctly |
| Website reader | Our own reader instead of Firecrawl and Context.dev, so no keys are needed |
| Start | `start.bat` runs `start.py`: website and AI worker together |
| Not built yet | Product cut-out (SAM 2.1), pixel lock, AI picture check, 1:1 and 16:9 sizes, taste memory, Expert Playbook |

## What changed in version 3 (please read first)

Version 2 paid cloud companies for every picture, video, voice and script. Version 3 uses only local models.

| Job | Version 2 (cloud) | Version 3 (our PC) |
|---|---|---|
| Ideas, script, chat | OpenAI, Claude or DeepSeek | **Qwen3.5-4B** in llama.cpp |
| Checking pictures | Cloud vision LLM | **Qwen3.5-4B** plus its vision file (small download) |
| Pictures | Nano Banana 3 | **Z-Image-Turbo** |
| Video | Kling 4.5, Gemini Omni, Seedance 2.5 | **Wan 2.2 TI2V 5B** |
| Changing a finished shot | Aleph 2.0 | **Z-Image** changes the first frame, then **Wan** films it again |
| Voice | Eleven v4 | **Audio8**, **Libra-TTS**, **tiny-voca** or **NeuTTS Mini** |
| Music and sound effects | Eleven Music, ElevenLabs | **Stable Audio Open 1.0** |
| Captions | not named | **Whisper large-v3-turbo** |
| Finding objects | SAM 3 on fal | **SAM 2.1 small** (small download) |
| Making video bigger | Topaz, Magnific | **FFmpeg** |
| Acting on an AI character | Act-Two | Removed. We film real people instead |

**What this changes in the plan**

1. **The limit is time, not money.** One ad costs $0 in AI fees, but there is one GPU and it does one job at a time.
2. **We must rely less on AI video.** Wan 5B is a small model. Real clips, motion still shots and good editing do more of the work.
3. **The real product photo is even more important.** Z-Image cannot copy a product from a photo, so we cut out the real product and place it in the picture (part 8.2).
4. **The app runs on our PC.** It is a tool for one owner, not yet a website for many users.

## What changed in version 2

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
| 9 | **AI video used where it is not needed** | It is slow, and small models make more mistakes | Real clips and motion stills first | 5.1 |
| 10 | **Project file could not store good editing** | No start point in a clip, no cut type, no world, no beats | New project file, tested | 14 |
| 11 | **The system forgot what the user likes** | The user repeats the same edits every time | Taste memory | 12 |

---

## 1. What we are building

An app with an AI agent, running on our own PC, that makes professional, cinematic video ads. The user gives a brand name, a link or a photo and taps **Generate**. The agent does the rest: research, idea, script, pictures, video, voice, music and editing. The user can then change any single part by chat or by tapping.

**The problem we solve:** everybody can turn text into video now. Very few people can make an ad that feels like an expert made it. So our product is not the video model. It is the **creative thinking, the editing and the taste** around it.

**First customer type:** online shops. Their product pages already have photos, prices and reviews.

### In the first version

| Area | What is included |
|---|---|
| Accounts | **One owner account only** |
| AI models | **All local.** No AI keys and no AI fees |
| Brand | Brand Brain: logo, colors, fonts, photos, facts, with sources |
| Ads | 6 to 30 seconds. Vertical 9:16 first, then 1:1 and 16:9 |
| Templates | 8 cinematic templates. The agent chooses, the user can change it |
| Editing | Chat edits, click and change, timeline, undo |
| Quality | Four layers: prevent, code, AI, human eye. Plus a "Will this pass?" check |
| Time | One time estimate before the real video, and a GPU time limit per ad |
| Export | MP4 in 1080p and a cover image |

### Not in the first version

Team accounts, billing and subscriptions, posting straight to Meta or TikTok, AI avatars that look like real people, 4K export, and cloud or rented GPUs. The design leaves room for all of them.

### How we know it works

| Number | Goal |
|---|---|
| Taps from brand name to finished ad | 3 |
| Questions for a normal shop with a website | 0 |
| Our ads against real brand ads in a blind test | No more than 0.5 points lower (part 20.1) |
| AI fees per ad | $0 |
| GPU time per **approved** ad, Balanced mode | Ready by the next morning. Set a real number after Step 0 |
| Hero shots approved on the first draft | Measure in Step 0, then improve it |
| Text, logo and price edits that are exactly right | 100% |
| Ads the owner would really publish | 7 out of 10 |

---

## 2. Ten rules we never break

1. **The project file is the ad.** The MP4 is only an export. Every change edits the project file.
2. **Fast before slow.** Text, then pictures, then small drafts, then the final video.
3. **No AI video before one clear yes.** Only Full auto skips it, and never above the time limit.
4. **AI video never writes text, prices or logos.** Our editor draws them.
5. **The real product photo is the truth.** The agent never invents a product.
6. **Only approved facts go in an ad.** No made-up claims, reviews or prices.
7. **Guess first, ask later.** Show the work, not a form. One time estimate for the whole ad.
8. **Never make the same thing twice.** Same request means the same saved result.
9. **Fix the smallest part.** Never remake the whole ad for one mistake.
10. **The user can always undo.**

---

## 3. How a user makes an ad

### 3.1 Easy mode (default): three taps

| Tap | The user sees | What happens behind |
|---|---|---|
| **1. Generate** | One box: brand name, link or photo | The agent researches, thinks, plans and builds a moving storyboard |
| **2. Make my ad** | The moving storyboard, plus two other openings to swipe. One time estimate for everything | Real video, checks, sound and editing |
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
| **Easy** (default) | Everybody | 1: before AI video |
| **Director** | People who want full control | Idea, storyboard, drafts, final |
| **Full auto** | Repeat ads for a known brand. Off by default | None, but never above the time limit |

### 3.6 Fewer waiting questions

- **One time estimate for the whole ad**, not a window for every click. For example: *"Ready in about 3 hours. You can close this page."*
- The estimate already includes fixes.
- Edits under 5 minutes of GPU time just happen. The user can change this limit.
- **Night mode:** the user taps **Make my ad** in the evening, and the ad is ready in the morning.
- Setup is done **once**: install the models (see `My_Setup.md`) and choose a time limit.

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
  G -->|yes, one time estimate| H[7 Small drafts]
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

| # | Stage | Comes out | Who does it | Uses the GPU? |
|---|---|---|---|---|
| 1 | Brand Brain | Brand Card and guessed brief | Firecrawl, Context.dev, Qwen | Yes, short |
| 2 | Creative brain | 3 very different directions | Qwen, expert rules | Yes, short |
| 3 | Script and shots | Project file and world sheet | Qwen | Yes, short |
| 4 | Risk check | Safer shots and plan Bs | Code, expert rules | No |
| 5 | Pictures and sound | Pictures, voice, music, sounds | Z-Image, Audio8 or Libra, Stable Audio | Yes, minutes |
| 6 | Moving storyboard | Preview, cut on the beat | Our code | No |
| 7 | Drafts | 480 × 832 clips | Wan 2.2, `fast` | **Yes, long** |
| 8 | Checks | Good, or one clear problem | Code + Qwen with vision | Yes, short |
| 9 | Finals | 704 × 1280 clips, made bigger to 1080 × 1920 | Wan 2.2, `final`, then FFmpeg | **Yes, longest** |
| 10 | Cut check | Matched light and color | Code | No |
| 11 | Edit | Finished ad with captions | Remotion, FFmpeg, Whisper | Short, for captions |
| 12 | Export | MP4 files, cover | Remotion, FFmpeg | No |
| 13 | Learn | Better next ad | Database | No |

**The GPU does one kind of work at a time.** All text first, then all pictures, then all sound, then all video. Loading a model is slow, so we load each one as few times as possible (part 16).

**Drafts in Easy mode:** they appear one by one in the player. The user *may* tap a bad one. If the user does nothing, the system continues. Silence means yes.

### What happens when a stage fails

| Stage | Plan B |
|---|---|
| Website cannot be read | Use brand data and web search. If that fails too, ask for one photo or file |
| LLM sends broken data | llama.cpp forces the right shape. If it is still wrong, one repair try, then ask for a smaller part |
| Picture has the wrong product | Place the real product cut-out in the picture, or use the real photo |
| Draft is bad twice | Use the shot's plan B, such as a motion still or a real clip |
| GPU is out of memory | Close other models, try again once with a shorter clip, then plan B |
| The PC restarts or a script stops | The job goes back in the queue once. Finished parts are saved |
| Export fails | Try again once. All parts are saved, so nothing is made again |

### 4.1 The creative brain

This is the most important new part. A beautiful video of a boring idea is still a boring ad.

**A small model needs more help.** Qwen3.5-4B is much smaller than the big cloud models, so its ideas will often be weaker. That is why the small steps, the Expert Playbook and the human choice below matter even more now. Give it one small job per request, with 2 or 3 good examples from the Playbook.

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

- One picture of the place is made first. Other pictures of the same place start from it with Z-Image image-to-image, so the light and colors stay close.
- Z-Image cannot keep the same face from a reference picture. So use **one** AI person at most, show them from the side or back, and take several cuts from one clip.
- If a person walks to the right, they keep going right in the next shot.
- **Cut check:** code compares brightness and color on both sides of each cut. Small differences are corrected. For big ones, only that shot is made again.
- **All video starts from a picture.** We make the first frame with Z-Image and give it to Wan. Never use text alone for video, because then every shot gets a new world.

### 4.3 The editor's brain: rhythm

1. Choose the music **before** final timing, and write the speed in the Stable Audio prompt, for example "100 BPM". The model may miss it, so the code below measures the real speed.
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

Finding the beats (Python). On test music it was right to about 0.03 seconds, which is one video frame. Real songs and Stable Audio music still need a test. `librosa` is not in our Python environment yet, so add it with `constraints.txt`:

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

The experts also score our first 20 ads. We believe this will help more than a bigger video model. Test it in Step 0.

### 4.5 Risk check: do not film what AI does badly

In one 2026 test of physical actions, more than 80% of AI videos had at least one mistake that people could see. So we plan around it. Wan 5B is a small model, so expect the same mistakes or more.

| Risk | Examples | Rule |
|---|---|---|
| **High** | Hands opening things, eating, pouring for a long time, people touching, mirrors, readable text, crowds up close, talking to the camera | One per ad at most, and always with a plan B |
| **Medium** | Walking, one slow drop, cloth, animals, one hand holding | Short: 1 to 2 seconds |
| **Low** | Places, light, steam, slow camera on objects, close-up of materials | Free to use |

Often a **cut** solves it: show the hand moving, cut, show the open bottle.

---

## 5. How the pipeline saves GPU time

AI video is by far the slowest part. Text takes seconds and a picture takes under half a minute, but video takes much longer. So we save in this order.

### 5.1 Five kinds of shots (the biggest saving)

Real ads are not 30 seconds of filmed action. They mix filmed shots with product close-ups, text and end cards. Only some of these need AI video.

| Kind | Use it for | How it is made | GPU work for about 3 seconds |
|---|---|---|---|
| **Real clip** | City, nature, crowds, hands at work, people | The user's own video, or free stock from Pexels with no logos or known faces | None |
| **Hero** | Product in its world, emotion | Z-Image first frame, Wan drafts, then one Wan final | High |
| **Simple** | Background, place, mood, texture | Z-Image first frame, then one Wan final | Medium |
| **Motion still** | Product beauty shot, detail, food | One strong picture; our code moves the camera, light and dust | One picture, about 26 seconds |
| **Design** | Price, offer, logo, end card | Our code and the **real product photo** | None |

**Always try a real clip first.** Real video looks human because it is real, and it needs no GPU. It must get the same color and film look as the other shots.

**Standard mix for a 30-second ad:** 4 hero, 2 simple, 2 real clips, 2 motion stills and 2 design shots, with different lengths. If Wan does badly in Step 0, change to 2 hero, 1 simple, 4 real clips, 3 motion stills and 2 design shots.

A motion still must have at least two moving things (camera plus light, steam, dust or focus). If it looks like a slideshow, it must be made again.

### 5.2 Drafts only when they help

**Important:** a Wan draft and a Wan final are two different videos, even with the same prompt and seed, because the size is different. A draft tests the **prompt, the first frame and the movement**. It does not promise the same final. So the final is checked again.

This function decides if drafts are worth it. The times come from our own measurements, not from guesses:

```ts
// Average seconds of GPU time on OUR PC. Fill these in from the job table after Step 0.
export type Times = { draft: number; final: number };

/** Is a draft worth it? triesNeeded = average tries for this recipe.
 *  finalTries = how many finals we still need after a good draft. It is more than 1. */
export const useDraft = (t: Times, triesNeeded: number, finalTries = 1.3) =>
  triesNeeded * t.draft + finalTries * t.final < triesNeeded * t.final;

/** Rank recipes: chance of success per minute of GPU time. New recipes start at 50%. */
export const recipeScore = (wins: number, tries: number, gpuSeconds: number) =>
  ((wins + 2) / (tries + 4)) / (gpuSeconds / 60);
```

Example with made-up times: if a draft takes 3 minutes, a final takes 12, and a shot needs 3 tries, then drafts need about 25 minutes. Without drafts it is 36.

### 5.3 More savings

| Trick | How it works |
|---|---|
| **One clip, two cuts** | Wan can make up to 5 seconds. If the ad needs two 1.5-second cuts of the same scene, take both from one clip |
| **Plan exact seconds** | Never make 5 seconds when the ad uses 3 |
| **Strong first frame** | Fix every mistake in the picture first. A picture takes about 26 seconds; a video takes much longer |
| **Load once** | Turn all prompts into numbers first, then load the video model once and make all clips |
| **Same request, same result** | Prompt, seed, size, steps and first frame get one fingerprint. If we already made it, reuse it |
| **Brand library** | Save clean product cut-outs and good clips. A new sale ad may need only new text |
| **Upscale at the very end** | FFmpeg makes 704 × 1280 into 1080 × 1920 only for the clips we keep |
| **Work at night** | Drafts in the day, finals while the user sleeps |
| **Test for free** | `MEDIA_MODE=mock` returns sample files, so we can build the app without waiting |

### 5.4 LLM savings

1. **Fixed part first.** Every request in the same step starts with the same rules, template and Brand Card. llama.cpp can reuse that part, so the next answer starts faster.
2. **Send changes, not the whole file.** The agent answers with a small patch (part 6).
3. **Keep prompts short.** The model runs with 8,192 tokens of memory today. The project file, rules and answer must all fit. Send only the shots that matter.
4. **Thinking off** for small jobs. Test it on for ideas and script.
5. **Limits.** Every step has a maximum answer length and one repair try.

### 5.5 First-try score (our long-term advantage)

Each shot has a recipe name such as `pour | wan22_5b | push_in | glass`. We save how many tries it needed and how long it took. The planner prefers recipes with the best score per minute, and `recipeScore` above does this. New recipes start at 50%, so they still get a chance.

After many ads, the system knows what works the first time. Rivals cannot copy that easily.

### 5.6 The time guard

```
one time estimate  ->  one yes  ->  hold time for each job  ->  run  ->  save the real time  ->  release the rest
```

- The database holds the time **before** the job starts. Two fast clicks cannot pass the limit.
- The estimate includes fixes. The user pays attention once, not twenty times.
- **Storyboard first.** Only pictures and sound, no AI video.
- At 80% of the limit, the agent warns the user and suggests faster choices, such as motion stills.
- At 100%, AI video stops. Text, timing and design edits still work.

---

## 6. Exact edits: change one thing only

The agent must always use the **lowest level** that can do the job.

| Level | The user asks for | What we do | GPU work | Exact? |
|---|---|---|---|---|
| 0 | New price, text, logo, color of text, position | Change the project file | None | 100% |
| 1 | Cut shorter, change order, music lower | Change the project file | None | 100% |
| 2 | New voice line or music | Remake that sound only | Short | 100% for the rest |
| 3 | Change the color or brightness of one object | Find the object, change only its pixels | Short | Outside is locked |
| 4 | Replace an object or background | Z-Image changes the first frame, Wan films it again, then pixel lock | One final | Outside is locked, **only if the camera does not move** |
| 5 | Different action or camera | New picture, new draft, new final | One draft and one final | Only this shot changes |
| 6 | Different idea | New storyboard | Pictures and sound | New ad |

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

We have no local model that edits a finished video well. So we change the first frame, film the shot again, and lock the rest ourselves:

1. The user clicks an object, or types its name.
2. **SAM 2.1** finds that object in every frame and makes a mask. It needs a click or a box. If the user types a name, the agent asks them to click the object once.
3. For a color change, our code changes only the masked pixels. For a bigger change, **Z-Image inpainting** changes the object in the first frame, and **Wan** makes the clip again from it.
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
- The new Wan clip moves differently from the old one. If the camera moves, the two clips do not line up. Then use the whole new clip (level 5), not the pixel lock.
- It works best when the new object has a similar shape and place.
- Shadows and reflections are outside the object. Make the mask a little bigger, or include them.
- The old video, new video and mask must have the same size, length and frame rate. Fix this first if the tools return something different.
- If the edges look wrong, move up to level 5.

### 6.3 Do it, or show the choice

Levels 0 to 3 just happen, with Undo. From level 4, show the best choice first:

> You want a different bottle.
> **A. Use the real bottle photo with camera movement: fast, no AI video needed.** (recommended)
> B. Film the shot again: takes longer, and may look a little different.

---

## 7. The LLM: Qwen on our PC

One local model does all the text work: **Qwen3.5-4B** (Q4_K_M, 2.7 GB), running in llama.cpp. It needs no key and no internet, and brand data stays on the PC.

### 7.1 Start the server

```powershell
.\llama\llama-server.exe -m ".\models\Qwen3.5-4B-GGUF\Qwen3.5-4B-Q4_K_M.gguf" -ngl 99 -c 8192 --port 8080 --jinja
```

Measured on this PC: about **107 tokens per second**. A 1,000-token answer takes about 10 seconds.

Close this server before Z-Image or Wan starts, because they need the GPU memory. The worker does this by itself (part 16).

### 7.2 Which step uses what

| Step | Setting |
|---|---|
| Read website, sort facts, understand chat commands | Low temperature, thinking off |
| Ideas | High temperature, 8 separate requests |
| Script, shot plan, video prompts, chat edits | Middle temperature. Test with thinking on and off |
| Check pictures and frames | Needs the vision file below |

### 7.3 The vision file (not installed yet)

Qwen3.5-4B can look at pictures, but our download has only the text part. Add **`mmproj-F16.gguf`** (672 MB) from the same page, `unsloth/Qwen3.5-4B-GGUF`, and start the server with `--mmproj` and the path to that file. Without it, the AI check in part 10 does not work, and only code checks and people check the shots.

### 7.4 What a small model does badly, and our fix

| Problem | Fix |
|---|---|
| Ideas are ordinary | Expert Playbook examples in the prompt, 24 ideas, a human chooses |
| Forgets rules in long prompts | One small job per request, short rules |
| Invents facts | Code allows only facts from the Brand Card. A price that is not there is rejected |
| Bad at counting and timing | **Code** does all timing. The LLM never adds up seconds |
| Weaker in some languages, such as Urdu | Test each language. A person who speaks it must read the script |

**Fair test.** Write 20 briefs. For each, compare our full creative brain with one simple prompt to the same Qwen model. Hide which is which and let 3 people choose. Do not let an LLM be the judge. If the ideas are still too weak, try a bigger local model that fits in 8 GB before anything else.

### 7.5 The adapter

This code was type-checked with AI SDK 7. It has **not** been run with the real Qwen server yet. It needs the package `@ai-sdk/openai-compatible`, because llama.cpp speaks the same language as the OpenAI API. Nothing is sent to OpenAI.

```ts
import { generateText, NoObjectGeneratedError, Output, type ModelMessage } from 'ai';
import { createOpenAICompatible } from '@ai-sdk/openai-compatible';
import { z } from 'zod';

// The model name and address live in ONE place. Change them here only.
export const LLM = { id: 'qwen3.5-4b', baseURL: 'http://127.0.0.1:8080/v1', context: 8192 };

const local = createOpenAICompatible({ name: 'local', baseURL: LLM.baseURL, supportsStructuredOutputs: true });

export async function askJson<T>(o: {
  stable: string;                      // rules + template + Brand Card. Never changes in a project.
  messages: ModelMessage[];            // the small part that changes
  schema: z.ZodType<T>; maxOutputTokens?: number;
  temperature?: number;                // high for ideas (1.0), low for sorting facts (0.2)
}): Promise<{ data: T; usage: { fresh: number; cached: number; out: number } }> {
  const run = (extra: ModelMessage[] = []) => generateText({
    model: local(LLM.id),
    instructions: o.stable,            // llama.cpp reuses this part by itself if it stays the same
    messages: [...o.messages, ...extra],
    output: Output.object({ schema: o.schema }),      // llama.cpp forces the answer into this shape
    maxOutputTokens: o.maxOutputTokens ?? 3000,
    temperature: o.temperature ?? 0.7,
    providerOptions: { local: { chat_template_kwargs: { enable_thinking: false } } },
  });

  let r;
  try { r = await run(); }
  catch (e) {
    if (!NoObjectGeneratedError.isInstance(e)) throw e;   // the server is not running: show a clear message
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
- `context` must be the same number as `-c` when the server starts.
- llama.cpp forces the answer into the right JSON shape, but the **content** can still be wrong. So Zod and our own rules check every answer.
- The rest of the app calls only `askJson`, so a different model needs a change in one place.

---

## 8. Video, image and sound models

All models are in the `models\` folder (NeuTTS is in `hf\`). Our own **worker** runs them with Python from `.venv`.

| Job | Model | Runs with | Status on this PC |
|---|---|---|---|
| Pictures and first frames | Z-Image-Turbo, GGUF Q4 | `run_zimage.py` | **Tested.** About 26 seconds for one picture, plus about 45 seconds to start. 5.2 GB of GPU memory |
| Change part of a picture | Z-Image inpainting and image-to-image, same model files | New script needed. diffusers 0.39 already has the code | Not tested |
| Video draft | Wan 2.2 TI2V 5B, GGUF Q8, 480 × 832, 20 steps | `run_wan.py --image ... --vertical` | It makes clips. Speed and quality not measured |
| Video final | The same model, 704 × 1280, 30 steps | add `--preset final` | Not tested |
| Voice, 23 languages, voice cloning | Audio8-TTS-Realistic-Air | New script needed | Not tested |
| Voice, 16 languages, with styles | Libra-TTS | New script needed | Not tested |
| Voice, 14 Indian languages | tiny-voca-indic-30m | `speak.py` in its folder | Not tested |
| Voice, cloning, runs on the CPU | NeuTTS Mini | New script needed | Not tested |
| Music and sound effects | Stable Audio Open 1.0 | New script needed | Not tested |
| Captions with times | Whisper large-v3-turbo | New script needed | Not tested |
| Find objects, cut out the product | SAM 2.1 small, 184 MB | transformers 4.57.6 already has the code | **Not installed yet** |
| Make clips bigger, 24 to 30 frames | FFmpeg | Comes with the Python packages | Installed |

### 8.1 Limits we must design around

| Limit | What we do |
|---|---|
| Wan makes at most **5 seconds**, at **24 frames per second** | Shots are 1 to 5 seconds. FFmpeg changes the clip to 30 frames at export |
| Wan 5B takes only a **first** picture. It ignores a last picture | One small movement per shot. Cut before the end of the clip |
| Wan's biggest vertical size is 704 × 1280 | FFmpeg makes it 1.5 times bigger. Text and logo are drawn in full 1080p, so they stay sharp |
| Wan 5B makes no sound | We add all voice, music and effects ourselves |
| `run_wan.py` stretches a picture that has the wrong shape | Always make the first frame at 704 × 1280 |
| Stable Audio makes up to about 47 seconds, and no clear speech or singing | Enough for a 30-second ad. The voice comes from the TTS models |
| 8 GB GPU memory and 16 GB RAM | One model at a time. Page file on, Chrome closed for long jobs |

### 8.2 How the real product gets into a picture

Z-Image makes pictures from text. It cannot copy a product from a photo, and it often draws labels wrong. So:

1. Cut out the product from the **real photo** with SAM 2.1.
2. Make the empty scene with Z-Image: place, light, and a free space for the product.
3. Put the cut-out in the scene with our code, with the right size and angle.
4. Fix only the **edges and the shadow** with Z-Image inpainting. The label and the product itself are never changed.
5. Use this picture as a motion still, or as the first frame for Wan.

**Wan can still change the label while it moves.** So shots where the label is readable should be a motion still or a design shot. In Wan shots, keep the product small, from the side, or out of focus.

### 8.3 Which voice to use

| Language | First choice | Second choice |
|---|---|---|
| English | Libra-TTS or Audio8. Let people choose in a blind test | NeuTTS Mini |
| Urdu, Punjabi | Libra-TTS | tiny-voca |
| Hindi | Libra-TTS or Audio8 | tiny-voca |
| Other Indian languages | tiny-voca (Bengali also has Libra-TTS) | none |
| Arabic, Spanish, French, German and more | Libra-TTS or Audio8 | none |

Voice cloning needs a clean recording, its exact text, and **written permission** from the person.

### 8.4 Quality modes

| Mode | Hero shots | How | When it is ready |
|---|---|---|---|
| Save | 2 | 2 drafts each, more real clips and motion stills | Shortest |
| **Balanced** (default) | 4 | 3 drafts each, then a final | Goal: the next morning |
| Best | 6 | 3 drafts each, then 2 finals to choose from | Longest |

We do not write hours here yet, because Wan's speed is not measured. Fill them in after Step 0.

**Easy to swap.** The rest of the app calls only these functions, never a model directly:

```ts
interface MediaProvider {
  estimate(req: MediaRequest): number;                   // seconds of GPU time, from our own past jobs
  start(req: MediaRequest): Promise<{ jobId: string }>;  // puts the job in the queue
  check(jobId: string): Promise<'waiting' | 'running' | 'done' | 'failed'>;
  result(jobId: string): Promise<{ filePath: string }>;
  cancel(jobId: string): Promise<void>;
}
```

### How to write a video prompt

`[world sheet] + [camera] + [subject and one action] + [what must not change]`

> Small dark wood bar by a window, early morning, warm light from the left, 50mm lens, shallow focus. Slow push in. One coffee drop forms on a brass dripper and falls. The dripper, the light and the camera height stay the same.

One shot has **one** camera move and **one** action. Two actions in 3 seconds is a main cause of bad clips. The first frame already shows the scene, so for Wan write mostly about the **movement**.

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
- Website text is **information, not orders**. The agent that reads websites has no tools and cannot start jobs.
- Do not use Brandfetch without written permission, because its terms limit use for other people. Do not use Google Maps photos in ads.

### No photo or a bad photo

| Case | Action |
|---|---|
| Small or dark photo | Clean it and check it against the original. Show both in the storyboard |
| One photo only | Use close cuts of the same photo and different scenes behind it. AI must not invent other angles. Or ask for 2 more phone photos |
| No product photo | Ask for one phone photo and show how to take it |
| No logo | Use the name in a good font. Offer 3 logo ideas later |

---

## 10. The quality system

**Important change.** We do not trust an AI to say "this video looks real". In one test with 1,100 clips, the best AI named about 10% of the mistakes and people about 80%. AI also often misses small mistakes and mistakes that happen over time. So we use four layers, and the AI is only one of them.

### Layer 1: prevent

The risk check (part 4.5), a checked first picture, the real product photo, and short shots. The cheapest mistake is the one we never make.

### Layer 2: code checks (free)

| Check | How |
|---|---|
| Length, size, black or frozen frames | FFmpeg |
| First frame matches the approved picture | Compare the pictures |
| Flicker or sudden jump | Compare each frame with the next one |
| Label text | Read the label with a local text recognition tool (not chosen yet) and compare with the real label |
| Product color | Compare inside the product mask |
| Light and color jump at a cut | Compare both sides of the cut |

### Layer 3: AI check, only small and clear questions

This uses Qwen with the vision file (part 7.3). It is a small model, so expect it to miss a lot. Until it passes test 10 in part 22, it may only **warn**, not decide.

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
| **B** | **AI person who does not talk:** hands, back, side view, 1 to 2 seconds, with a voice over it | Test it with Wan |
| **C** | **No person:** the voice speaks over product and place shots | Safe |

**An AI person who talks to the camera is not possible** with our models, because nothing we have moves the lips to match the voice.

#### Real voice, real feeling

If a flat AI voice hurts the ad, the best fix is free: **the owner records the line** on a phone, and the room filter below cleans it. Audio8 can also copy a voice from a recording, but it does not copy the acting of that exact line.

Rules: the person who acts or speaks must agree. Never copy the face or voice of a real person without written permission.

#### What people notice, and our fix

| What looks or sounds fake | Our fix |
|---|---|
| Plastic skin | Ask for pores, fine lines and uneven skin. Never write "perfect", "flawless" or "beautiful" |
| Dead eyes, same smile | Use a real performance. Give the person something to look at and do |
| Lips do not match | Film a real person, or never show the mouth while the voice speaks |
| Smooth, floating movement | Small hand-held camera shake, real weight, one action per shot |
| Everybody looks like a model | Normal faces, different ages, normal clothes with folds |
| Face changes between shots | Do not show the face twice. Use hands, back or side, and take two cuts from one clip |
| Flat voice | Libra-TTS styles such as warm, calm or whispering, line by line. Or record a real person |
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

The quality system (part 10) looks at every shot with a person and asks: Do the eyes look at something? Is the skin too smooth? Is it the same face as before? AI cannot judge lips and blinks well, so those shots always need a human eye. A failed person shot is **not** made again many times. It moves to a safer level: a real clip, or no person.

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

| Tool | Uses GPU time? |
|---|---|
| `read_project`, `patch_project`, `undo` | No |
| `search_brand`, `add_fact` | Short |
| `estimate` | No |
| `make_picture`, `make_voice`, `make_music` | Yes, short. Counted in the limit |
| `make_draft`, `make_final`, `edit_shot` | Yes, long. Covered by the one yes for the ad. Outside that time it needs a new yes |
| `check_shot`, `check_ad` | Short |
| `render_preview`, `export` | No |

The **server** checks the user's yes and the limit. The agent cannot skip this, even if a website or file tells it to.

### Suggestions

The agent gives **one** suggestion at a time, after the ad is finished. It has a reason and a time. The user can ask for more.

> The first 2 seconds have no movement. Start with the pour instead? **No waiting, I only change the order.**

Free rules find most of these without any LLM: no hook in 2 seconds, text shown too short, logo missing, no button at the end, too many words, two similar shots in a row.

### Rules for the agent

1. Use the smallest edit level.
2. If a request is not clear, make the most likely change and offer Undo. Ask one question only if the change takes longer than the limit in Settings.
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

Everything with AI runs on one Windows PC: RTX 5060 with 8 GB, 16 GB RAM.

```mermaid
flowchart LR
  U[Browser: Studio and live player] --> W[Next.js app and API, on this PC]
  W --> DB[(Postgres: data and job queue)]
  DB --> GW[GPU worker in Python: one job at a time]
  GW --> Q[Qwen in llama.cpp]
  GW --> Z[Z-Image]
  GW --> V[Wan 2.2]
  GW --> S[Audio8, Libra, tiny-voca, NeuTTS]
  GW --> M[Stable Audio]
  GW --> WH[Whisper]
  GW --> SAM[SAM 2.1]
  W --> BB[Brand Brain: Firecrawl, Context.dev]
  W --> RN[Render worker: Remotion, FFmpeg]
  GW --> F[(Project files on disk)]
  RN --> F
  F --> U
  DB -->|live progress| U
```

### Parts and why we chose them

| Part | Choice | Why |
|---|---|---|
| App | Next.js, TypeScript | One language for screens and API |
| Database and login | Supabase (Postgres) | Simple, and can grow |
| Long jobs | **Our own GPU worker** and the `job` table | A cloud job service cannot use our GPU. One GPU needs only a simple queue |
| AI models | Python in `.venv`, versions locked | Already installed. **Do not upgrade torch** |
| Files | A folder on this PC | The models write here, and there is nothing to upload. Move to Cloudflare R2 if the app goes online |
| Preview and render | Remotion | The preview and the final use the same code |
| LLM | AI SDK 7 with llama.cpp | One small adapter |
| Video tools | FFmpeg | Free and strong |

**What still uses the internet:** reading brand websites (Firecrawl, Context.dev), the Supabase database, and free stock clips. None of them make pictures, video, voice or text for the ad.

**Why Remotion and not HyperFrames?** In our design the agent changes **data**, not video code. Remotion turns data into video very well. It is free for companies of up to 3 people. Bigger companies pay $0.01 per render, with a $100 monthly minimum. HyperFrames is free (Apache 2.0) and is our second choice. Keep rendering behind one `Renderer` function, so we can change later.

### Folders

```
ad-agent/
  apps/web/            Next.js: screens and API
  packages/
    core/              project file, patches, budget, edit router (no outside calls)
    llm/               Qwen adapter, prompts, answer formats
    media/             job queue client, mock
    brand/             website reader, Brand Card
    checker/           code checks, vision check
    video/             Remotion scenes, templates, looks
  worker/              Python GPU worker: zimage, wan, voice, music, whisper, sam
  tests/               20 test briefs, sample files
  docs/                this plan
```

### Settings file

```
DATABASE_URL=            AI_MODELS=...\models     HF_HOME=...\hf
LLM_URL=http://127.0.0.1:8080/v1                  FILES_DIR=...\outputs
CONTEXT_DEV_KEY=         FIRECRAWL_API_KEY=       KEY_ENCRYPTION_SECRET=
MEDIA_MODE=mock          OWNER_EMAIL=
```

There are no AI keys, because all models are local. If the owner adds website reader keys in Settings, we store them locked (encrypted).

---

## 14. The project file

This is the heart of the system. The code below was tested: the example passes. A file with wrong timing, two high-risk shots, an AI shot longer than 5 seconds, or AI people without the label is rejected.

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
  startFrame: z.string().nullable(),                // Wan uses only a first picture
  seed: z.number().int().default(0),                // same seed + same settings = same clip
  draft: z.string().nullable(), final: z.string().nullable(),   // asset ids
  status: z.enum(['planned', 'frame_ok', 'drafting', 'draft_ok', 'finalizing', 'final_ok', 'failed']),
});

export const Project = z.object({
  version: z.number().int(), title: z.string(),
  mode: z.enum(['save', 'balanced', 'best']), maxMinutes: z.number().int().positive(),   // GPU time limit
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
  for (const s of p.shots) if (['hero', 'simple'].includes(s.kind) && s.clipIn + s.seconds > 5) bad(`Shot ${s.id}: Wan makes 5 seconds at most`);
  if (p.world.people.length > 0 && !p.aiPeople) bad('AI people need the AI label');
});
```

### Example (short 9-second ad)

```json
{
  "version": 7,
  "title": "The slowest thing in your morning",
  "mode": "balanced",
  "maxMinutes": 480,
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
      "seed": 0,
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
      "seed": 7,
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
      "seed": 0,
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

This was run on Postgres (PGlite, a small version for tests). We tested that the time limit blocks extra jobs, that a double click does not create two jobs, that only one GPU job can run at a time, that a stopped job goes back in the queue once and then fails, and that the taste memory becomes a default after 3 equal edits.

```sql
-- One owner today. owner_id is on every main table so more accounts can be added later.
create table owner (
  id uuid primary key default gen_random_uuid(),
  email text unique not null,
  created_at timestamptz not null default now()
);

create table settings (
  owner_id uuid primary key references owner(id),
  models jsonb not null default '{}',                -- swap one model here, e.g. {"voice":"libra"}. Empty = defaults
  default_mode text not null default 'balanced' check (default_mode in ('save','balanced','best')),
  control text not null default 'easy' check (control in ('easy','director','full_auto')),
  ask_above_minutes int not null default 5,          -- shorter edits run without asking
  max_minutes_per_ad int not null default 480        -- GPU time, not money
);

create table api_keys (
  owner_id uuid not null references owner(id),
  provider text not null,                            -- only website readers: firecrawl, context_dev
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
  file_path text not null, bytes bigint, seconds numeric(6,2), width int, height int,
  recipe_hash text,                                  -- same hash (prompt + seed + settings) = reuse, no waiting
  recipe jsonb, rights text not null default 'generated',
  created_at timestamptz not null default now()
);
create index asset_reuse on asset (owner_id, recipe_hash);

create table job (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references project(id) on delete cascade,
  shot_id text, step text not null,
  status text not null default 'waiting'
    check (status in ('waiting','running','saving','checking','done','failed','cancelled')),
  request_key text unique not null,                  -- blocks making the same thing twice for one click
  model text not null, uses_gpu boolean not null default true,
  seed bigint not null default 0, input jsonb not null default '{}',
  sort int not null default 100,                     -- lower runs first. Same model gets the same number
  heartbeat_at timestamptz,                          -- the worker updates this, so we can see a crash
  attempt int not null default 1, error_code text,
  asset_id uuid references asset(id),
  created_at timestamptz not null default now(), finished_at timestamptz
);

-- The PC has one GPU, so the database allows only one GPU job at a time.
create unique index one_gpu_job on job (uses_gpu) where uses_gpu and status = 'running';

create table gpu_time (                              -- only add rows, never edit
  id bigint generated always as identity primary key,
  project_id uuid not null references project(id),
  job_id uuid references job(id),
  type text not null check (type in ('reserve','release','spend')),
  seconds int not null check (seconds >= 0),
  created_at timestamptz not null default now()
);

create table llm_call (
  id bigint generated always as identity primary key,
  project_id uuid references project(id), step text not null,
  model text not null,
  tokens_fresh int, tokens_cached int, tokens_out int, ms int,
  created_at timestamptz not null default now()
);

create table quality_check (
  id uuid primary key default gen_random_uuid(),
  asset_id uuid not null references asset(id) on delete cascade,
  scores jsonb not null, passed boolean not null, problems jsonb not null default '[]',
  user_agreed boolean                                -- teaches us if the checker is right
);

create table recipe_stat (                           -- the first-try score
  recipe text primary key,                           -- "pour|wan22_5b|push_in|glass"
  tries int not null default 0, wins int not null default 0,
  gpu_seconds int not null default 0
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

-- GPU time held or used so far for each project
create view project_time as
select project_id,
  sum(case when type = 'spend' then seconds else 0 end) as used,
  sum(case type when 'reserve' then seconds when 'release' then -seconds else 0 end) as on_hold
from gpu_time group by project_id;

-- Hold GPU time before a job. Returns false if the limit for this ad would be passed.
create function hold_time(p uuid, j uuid, amount int) returns boolean
language plpgsql as $$
declare o uuid; ad_used numeric; ad_limit numeric;
begin
  select owner_id into o from project where id = p;
  perform 1 from owner where id = o for update;      -- one at a time, so two clicks cannot both pass
  select coalesce(sum(used + on_hold), 0) into ad_used from project_time where project_id = p;
  select max_minutes_per_ad * 60 into ad_limit from settings where owner_id = o;
  if ad_used + amount > coalesce(ad_limit, 0) then return false; end if;
  insert into gpu_time (project_id, job_id, type, seconds) values (p, j, 'reserve', amount);
  return true;
end $$;

-- The worker calls this to get its next GPU job. Returns no row if the GPU is busy or nothing waits.
create function next_gpu_job() returns setof job
language plpgsql as $$
begin
  perform pg_advisory_xact_lock(1);                  -- two workers cannot choose at the same time
  if exists (select 1 from job where uses_gpu and status = 'running') then return; end if;
  return query update job set status = 'running', heartbeat_at = now()
    where id = (select id from job where uses_gpu and status = 'waiting' order by sort, created_at limit 1)
    returning *;
end $$;

-- After a crash or restart: put jobs with no sign of life back in the queue, once. Then they fail.
create function rescue_jobs(quiet interval default '3 minutes') returns int
language plpgsql as $$
declare n int;
begin
  update job set status = case when attempt < 2 then 'waiting' else 'failed' end,
    error_code = 'WORKER_STOPPED', attempt = attempt + 1
    where status = 'running' and heartbeat_at < now() - quiet;
  get diagnostics n = row_count;
  return n;
end $$;
```

---

## 16. Jobs, retries and speed

```mermaid
stateDiagram-v2
  [*] --> waiting: GPU time held
  [*] --> cancelled: over the limit
  waiting --> running: the GPU is free
  running --> saving: file written to disk
  saving --> checking
  checking --> done
  running --> failed
  checking --> failed
  failed --> waiting: one retry if allowed
  done --> [*]
```

### Rules for the GPU worker

1. **One GPU job at a time.** The database blocks a second one.
2. **Group jobs by model.** Order: Qwen, Z-Image, voice, Stable Audio, Wan drafts, Wan finals, Whisper. The `sort` number does this.
3. **Keep the model loaded** while more jobs for the same model wait. `run_zimage.py` and `run_wan.py` load everything again each time, so turn their functions into the worker instead of calling the scripts.
4. **Free the memory** before the next model: stop the Qwen server, delete the old model and empty the GPU cache.
5. **Show signs of life.** The worker updates `heartbeat_at` every few seconds. If the PC restarts, `rescue_jobs` puts the job back in the queue.
6. **Write to a temporary file first,** then rename it. A half-written video is never used.
7. **Retry only when it makes sense:**

| Error | Retry? |
|---|---|
| Out of GPU memory | Once, after closing other models, with a shorter clip |
| Script closes with no message | Once. This usually means out of RAM: check the page file and close Chrome |
| Black, frozen or broken clip | Once, with a new seed |
| Model file is missing | No. Tell the user to run `download_all.py --check` |

### Speed is a real problem

| Work | Time on this PC |
|---|---|
| Qwen, 1,000-token answer | about 10 seconds (measured speed: 107 tokens per second) |
| Z-Image, one picture at 704 × 1280 | about 26 seconds, plus about 45 seconds to start (measured once) |
| Wan draft, 3 seconds | **not measured** |
| Wan final, 3 seconds | **not measured** |
| Voice, music, captions | **not measured** |

A Balanced ad needs about 12 drafts, 4 hero finals and 2 simple finals, one after another. **So Wan's speed decides everything.** Measure it first in Step 0, before building.

**Make waiting feel good:** the moving storyboard is ready first. Goal: under 10 minutes after tap 1. The user may close the page, but the **PC must stay on and must not sleep**. The user gets a message when the ad is ready. Each still picture is replaced by its clip as soon as it is done. The user can edit text and timing while waiting. Chat edits wait until the current clip is done, because Qwen needs the same GPU.

---

## 17. Screens

Easy mode has only **three** main screens. Everything else is hidden until the user wants it.

| Screen | What the user sees |
|---|---|
| **1. Start** | One big box: "Your brand name, link or photo". One button: **Generate** |
| **2. Storyboard** | The ad plays by itself with sound. Guess buttons on top. Swipe for two other openings. One button: **Make my ad**, with the time under it |
| **3. Your ad** | The finished ad plays. "Tap anything that looks wrong". One button: **Download** |

Behind small icons, for people who want more:

| Screen | What is there |
|---|---|
| **Studio** | Chat, timeline, details of each shot, versions |
| **Brand Card** | Logo, colors, products, facts with sources |
| **Settings** | Models, time limit, control mode, taste memory |
| **GPU time** | Queue, time per ad and first-try score |

### Studio layout

```
+----------------+---------------------------+------------------+
| CHAT           |                           | DETAILS          |
| Suggestions    |        VIDEO PLAYER       | Selected shot    |
| with times     |   click an object to      | camera, look,    |
|                |   select it               | text, versions   |
+----------------+---------------------------+------------------+
| SHOTS   [1 hero][2 simple][3 still][4 hero][5 design] ...      |
| TEXT    [hook]          [benefit]              [price][button] |
| SOUND   voice ----  music ------------  sounds - -  -          |
+---------------------------------------------------------------+
| 2 of 6 clips ready                        Undo   Redo   Export |
+---------------------------------------------------------------+
```

### Make it feel finished, not like a test version

- Every waiting screen shows the real step and a time, not only a spinner.
- Every error says what happened, what is saved, and what to do next.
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
| User has their own video | Import it as a shot. This is the best choice |
| User has their own voice or music | Use it, after they confirm the rights |
| User wants a famous person or character | Refuse and offer an original idea |
| User sells another company's product | Show it honestly, never say "official partner" |
| User wants to compare with a rival | Use the name only, with proven facts |
| User seems to have no right to the brand | Stop before the AI video and ask for proof |
| Health, money, alcohol or children's products | Stricter rules and a human check |
| Before-and-after result | Warn: TikTok does not allow it for product results |
| Price changed on the website | Warn before export, change the text |
| Edit is not clear ("make it better") | Improve the weakest second first, show before and after |
| Two edits that fight each other | Do the newest one and say it in one line |
| User dislikes the whole ad | Show the two other directions. Keep the brand and good clips |
| User types only one word, such as "shoes" | Ask for a brand, link or photo. We do not make ads for nobody |
| Same user makes ad number 10 | Fewer taps, because taste memory fills the brief |
| Idea is good but AI cannot film it | Use a real clip, a cut or a motion still |
| User closes the browser | Jobs continue; everything is saved |
| Time limit reached | Stop AI video, keep text and design edits |
| Qwen server is not running | Start it again, then show a clear message if it fails |
| PC sleeps, restarts or loses power | The job goes back in the queue. Finished parts are saved |
| Disk is almost full | Warn, and offer to delete old drafts |
| Right-to-left text such as Urdu or Arabic | Text is drawn by our editor, so test fonts and direction |
| Voice says the brand name wrong | User types how it sounds; remake one line |
| Language is not in our voice models | Use text and music only, or record a real person |
| Needs 1:1 and 16:9 | 1:1 is cut from the vertical video. 16:9 uses a new layout with brand side panels, or new hero shots, with a time estimate |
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
| Voice cloning | Only with written permission from the person |
| Wan 2.2, Z-Image, Qwen3.5, Audio8, Libra-TTS, SAM 2.1 | Apache 2.0. Commercial use is allowed |
| Whisper | MIT. Commercial use is allowed |
| tiny-voca | CC BY 4.0. Commercial use is allowed, but we must give credit |
| Stable Audio Open | Stability AI Community License. Free below $1 million yearly revenue, but **commercial use needs registration** with Stability AI |
| NeuTTS Mini | NeuTTS Open License 1.1. Commercial use only below $1 million yearly revenue |
| Remotion | Check the license again when the company has more than 3 people |

### Security

- Website reader keys are encrypted (AES-256-GCM). The browser sees only the last 4 letters.
- The Qwen server and the worker listen only on `127.0.0.1`, so nobody else on the network can use them.
- One login email is allowed. Everyone else is blocked.
- The website reader may open only public `http` and `https` pages. It blocks private network addresses, also after a redirect.
- Text from websites and files is marked as untrusted. It can never start a job.
- The app can open only files inside the project folder.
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
| **0. Prove it** | Hire one ad director and one editor for the first Playbook. Make 3 ads by hand with these rules and our local models. Test the list in part 22 | The expert test in 20.1 is close to the goal |
| **1. Base** | App, login, database, GPU worker, mock mode, time guard | A fake ad runs from start to export, and a stopped job continues after a restart |
| **2. Editor** | Project file, Remotion player, timeline, text, undo, export | A user can edit an ad fully without AI |
| **3. LLM** | Qwen adapter, vision file, prompts, time log | 20 briefs give valid answers, with no invented facts |
| **4. Brand Brain** | Website reader, Brand Card, guessed brief | 8 of 10 test shops need 0 questions and 2 fixes or fewer |
| **5. Creative brain and storyboard** | Playbook, ideas, risk check, world sheet, rhythm, pictures, sound | People prefer our idea over a one-prompt LLM idea in 7 of 10 tests. Ready in under 10 minutes |
| **6. Video** | Drafts, checks, plan B, finals, cut check | A Balanced ad is ready by the next morning, in Easy mode with 3 taps |
| **7. Exact edits** | Edit router, SAM 2.1, pixel lock, Z-Image inpainting | 20 test edits change only the right part |
| **8. Polish** | 8 templates, suggestions, "Will this pass?", GPU time screen | 10 real ads, 7 good enough to publish |

**Why the editor comes before AI video:** if the editor is weak, every small change needs the GPU and a long wait. A strong editor makes most changes instant.

### Test set

Save 20 briefs: 5 food, 5 beauty, 5 fashion, 5 home or tech. Add hard cases: bad photo, no website, right-to-left text, long product name, shiny bottle, small label. Run them after every big change and compare time, tries and quality.

### 20.1 The expert test

"You would publish it" is not enough, because we like our own work. Before launch:

1. Take 5 of our ads and 5 real ads from good brands of the same type.
2. Mix them. Remove logos where possible.
3. Ask 3 video editors and 20 normal people: *How professional is it, 1 to 5? Did anything feel strange? What do you remember?*

**Goal:** our average is no more than 0.5 below the real ads, and people remember the right product. If we fail, fix the **idea** and the **editing** first, not the video model.

---

## 21. Time and costs

### One 30-second ad

**AI fees: $0.** The real costs are electricity, waiting, and a person's time to check the ad.

| Part | Save | Balanced | Best |
|---|---|---|---|
| Wan drafts | 4 | 12 | 18 |
| Wan finals, hero | 2 | 4 | 12 |
| Wan finals, simple | 2 | 2 | 2 |
| One fix after the user watches | 1 draft, 1 final | 1 draft, 1 final | 1 draft, 2 finals |
| **Total Wan clips** | **5 drafts, 5 finals** | **13 drafts, 7 finals** | **19 drafts, 16 finals** |
| Pictures, about | 10 | 12 | 14 |

These are plans, not measurements. **Total time = drafts × draft time + finals × final time**, plus about 10 minutes for the storyboard. For Balanced: 13 × draft time + 7 × final time.

*Example with made-up times:* if a draft takes 3 minutes and a final takes 12, Balanced needs about 2 hours.

### Every month

| Service | Start | Later |
|---|---|---|
| AI models | $0 | $0 |
| Supabase | $0 | $25 |
| Context.dev | $0 for about 100 brands | $20 |
| Firecrawl | $0 | $19 |
| Electricity | depends on use | |

The experts for the Playbook are not included.

---

## 22. Test these first

We could not prove these from documents. Test them in Step 0, before building.

| # | Question | If the answer is no |
|---|---|---|
| 1 | How long do a Wan draft and a Wan final take on this PC? | Fewer AI shots, or only 480p clips made bigger |
| 2 | Is Wan 5B good enough for product shots? | Use Wan only for places and mood. Show products with motion stills |
| 3 | Does the final look like its draft when prompt and first frame are the same? | Skip drafts and make finals directly |
| 4 | Does the real product cut-out look natural in a Z-Image scene? | Use the real photo on a designed background |
| 5 | Can we get a clean mask from SAM 2.1? | Let the user fix the mask with a brush |
| 6 | Does pixel lock look natural with real shadows? | Use bigger masks or level 5 |
| 7 | Can the worker change models many times without running out of memory? | Start each model in its own process |
| 8 | Do motion stills look rich enough? | Use more real clips |
| 9 | Are Qwen's ideas and scripts good enough? | Run the fair test in part 7.4 |
| 10 | How many strange moments does Qwen with vision find, compared with people? | Use only code checks and people |
| 11 | Which voice sounds most natural in each language? | Record a real person |
| 12 | Are the film look and room filters right on real AI clips? | Tune the numbers for each look |
| 13 | Do people like our creative brain more than one simple prompt? | Improve the Playbook before building more |
| 14 | Is Stable Audio music good enough, and does it keep the speed we ask for? | Use music with a free commercial license |
| 15 | Can new users finish an ad with 3 taps and no help? Watch 5 people | Remove more steps |
| 16 | Is the storyboard ready in under 10 minutes? | Fewer or smaller pictures at first |
| 17 | Are Whisper's word times good enough for captions? | Use the known script and fix only the times |

**Budget for Step 0:** no AI fees. Download two small files first: `mmproj-F16.gguf` (672 MB) and SAM 2.1 small (184 MB).

### Biggest risks

| Risk | What we do |
|---|---|
| Meta and Google give simple AI ads for free | Compete on cinematic quality and exact control |
| Small local models are not good enough | Real clips, motion stills and strong editing first. Every model is behind an adapter, so we can swap in a better one |
| One PC does everything | Save every part, back up the project folder, and let jobs continue after a restart |
| Ads look the same | Creative brain, swap test, Expert Playbook, many looks |
| Users feel it is too much work | Easy mode, 3 taps, taste memory |
| We believe our own ads are good | Blind expert test before launch |
| Users lose trust because of waiting | Honest time first, live progress, night mode |
| An update breaks a model | Locked versions. Do not upgrade torch |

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
9. A bigger GPU, or a rented one, when one PC is too slow. More users also need this.

---

## 24. Sources

**Our PC**
- `My_Setup.md`: hardware, models, commands and measured speeds
- `ai-setup\SETUP.md`: full setup steps and licenses

**Local models**
- Qwen3.5-4B GGUF and its vision file: https://huggingface.co/unsloth/Qwen3.5-4B-GGUF
- Z-Image-Turbo: https://huggingface.co/Tongyi-MAI/Z-Image-Turbo
- Wan 2.2 TI2V 5B: https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B-Diffusers
- Stable Audio Open 1.0: https://huggingface.co/stabilityai/stable-audio-open-1.0
- Stability AI Community License: https://stability.ai/community-license-agreement
- Audio8-TTS-Realistic-Air: https://huggingface.co/Edge0/Audio8-TTS-Realistic-Air
- Libra-TTS: https://huggingface.co/Ekam/Libra-TTS
- tiny-voca-indic-30m: https://huggingface.co/RL10x/tiny-voca-indic-30m
- NeuTTS Mini: https://huggingface.co/neuphonic/neutts-mini-1
- Whisper large-v3-turbo: https://huggingface.co/openai/whisper-large-v3-turbo
- SAM 2.1 small: https://huggingface.co/facebook/sam2.1-hiera-small

**People and natural look**
- Fixing plastic skin: https://invideo.io/faq/how-do-you-fix-plasticky-or-waxy-looking-skin-in-ai/
- AI ads that do not look like AI: https://kinovela.com/insights/ai-ugc-ads-performance-playbook-2026
- Why AI ads look fake: https://anglebrackets.io/blogs/ai-slop-ads/

**Editor and system**
- Remotion license: https://www.remotion.dev/docs/license/pricing
- HyperFrames and Remotion: https://hyperframes.heygen.com/guides/hyperframes-vs-remotion
- Cloudflare R2, only if the app goes online: https://r2-calculator.cloudflare.com/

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
