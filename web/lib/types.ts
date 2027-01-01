export type Shot = {
  id: string; kind: 'scene' | 'photo' | 'end'; scene: string; motion: string; voice: string; text: string;
  seconds: number; file: string | null; aiVideo: boolean; quality: 'fast' | 'final'; people: boolean;
  picture?: string | null;       // added by the server: file name of the picture, if it exists
};
export type Project = {
  language: string; world: string; shots: Shot[];
  end: { name: string; line: string; price: string; button: string };
  voice: { engine: string; name: string; style: string; on?: boolean };
  music: { prompt: string; volume: number; on: boolean };
  captions: boolean;
  /** The small 'AI-generated person' text on shots with a person. */
  label?: boolean;
};
export type Step = { step: string; status: string; progress: string | null; started: number | null; usual: number | null };
export type Ad = {
  id: string; title: string; input: string; createdAt: string; sample: boolean;
  photo: string | null; video: string | null; cover: string | null;
  details?: string; language?: string; seconds?: number;
  project?: Project | null; ideas?: { idea: string; lane: string }[]; idea?: number;
  version?: number; note?: string; reply?: string;
  writer?: string; reasoning?: boolean; voiceEngine?: string; voiceName?: string; voiceOn?: boolean; musicOn?: boolean; captionsOn?: boolean; aiLabel?: boolean; mood?: string;
  /** What the user chose to make. kind 'image' = this chat makes pictures, not a video. */
  make?: string; kind?: string; images?: string[]; imageSize?: string; imageQuality?: string;
  /** chat = made from a conversation; started = it is about a real ad, not only talk. */
  chat?: boolean; started?: boolean;
  // from the job queue
  status: 'making' | 'ready' | 'failed'; error: string | null; steps: Step[];
};
export type Change = { op: string; shot?: number; value?: string };

export const LANGUAGES: Record<string, string> = {
  en: 'English', ur: 'Urdu', hi: 'Hindi', pa: 'Punjabi', ar: 'Arabic', bn: 'Bengali', es: 'Spanish', fr: 'French', de: 'German',
  it: 'Italian', pt: 'Portuguese', ru: 'Russian', id: 'Indonesian', zh: 'Chinese', ja: 'Japanese', ko: 'Korean', ta: 'Tamil',
  te: 'Telugu', mr: 'Marathi', gu: 'Gujarati',
};
/** Size and quality of a single picture. The pixels are the same as SIZES in worker/store.py. */
export const IMAGE_SIZES: Record<string, string> = { auto: 'Auto, from your message', tall: 'Tall 9:16', portrait: 'Portrait 4:5', square: 'Square 1:1', wide: 'Wide 16:9' };
export const QUALITIES: Record<string, string> = { fast: 'Fast', standard: 'Standard', high: 'High' };
export const PIXELS: Record<string, Record<string, string>> = {
  fast: { tall: '544 x 960', portrait: '640 x 800', square: '720 x 720', wide: '960 x 544' },
  standard: { tall: '704 x 1280', portrait: '896 x 1120', square: '1024 x 1024', wide: '1280 x 704' },
  high: { tall: '1088 x 1920', portrait: '1280 x 1600', square: '1440 x 1440', wide: '1920 x 1088' },
};
/** What one message makes. */
export const MAKES: Record<string, { name: string; note: string }> = {
  auto: { name: 'Auto', note: 'Decided from your message' },
  video: { name: 'Video ad', note: 'Vertical video with sound' },
  image: { name: 'Image', note: 'One picture' },
};
export const WRITERS: Record<string, string> = { '9b': 'Qwen 3.5 9B', '4b': 'Qwen 3.5 4B, lighter' };
// The same list as VOICES in worker/brain.py.
export const VOICE_MODELS: Record<string, { name: string; languages: string[]; speakers: string[] }> = {
  libra: { name: 'Libra TTS', languages: ['en', 'zh', 'ja', 'ko', 'de', 'fr', 'es', 'it', 'pt', 'ru', 'ar', 'hi', 'pa', 'bn', 'ur', 'id'],
    speakers: ['nina', 'sofia', 'aliya', 'maya', 'omar', 'jon', 'bob', 'sam'] },
  audio8: { name: 'Audio8 TTS', languages: ['en', 'zh', 'ja', 'ko', 'de', 'fr', 'es', 'it', 'pt', 'ru', 'ar', 'hi', 'id'], speakers: [] },
  neutts: { name: 'NeuTTS Mini', languages: ['en'], speakers: ['nora', 'arthur'] },
  tinyvoca: { name: 'TinyVoca', languages: ['hi', 'bn', 'ur', 'pa', 'ta', 'te', 'mr', 'gu'], speakers: [] },
};
/** The moods offered, and the voice models that can change how they sound. */
export const MOODS = ['cheerful', 'excited', 'warm', 'calm', 'serious', 'dramatic'];
export const MOOD_ENGINES = ['libra', 'tinyvoca'];
/** The user's voice model and speaker, if they fit this language. Otherwise Libra, then TinyVoca. */
export function voiceFor(language: string, model = '', speaker = '') {
  const ok = VOICE_MODELS[model]?.languages.includes(language);
  const engine = ok ? model : VOICE_MODELS.libra.languages.includes(language) ? 'libra' : 'tinyvoca';
  const speakers = VOICE_MODELS[engine].speakers;
  return { engine, speaker: speakers.includes(speaker) ? speaker : speakers[0] ?? '' };
}
/** One chat message of the user and what came of it. */
export type Turn = { run: number; say: string; reply: string | null; state: 'queued' | 'making' | 'done' | 'failed'; error: string | null;
  /** This message asked for a picture; image is its file once it is made. */
  drawing: boolean; image: string | null; deleted?: boolean };
/** inLine: this ad waits because the GPU is busy with another one. */
export type Thread = { ad: Ad; turns: Turn[]; workerOn: boolean; inLine: boolean };
export type HistoryItem = { id: string; title: string; createdAt: string; cover: string | null; status: string; text: string };
export const STYLES = ['warm', 'cheerful', 'excited', 'sad', 'calm', 'serious', 'wry', 'tender', 'whispering', 'dramatic', 'documentary'];
export const MOTIONS: Record<string, string> = { push_in: 'Move closer', pull_out: 'Move away', pan_left: 'Move left', pan_right: 'Move right', hold: 'Almost still' };
export const STEP_NAMES: Record<string, string> = {
  start: 'Getting ready', change: 'Applying your changes', chat: 'Understanding your request', brand: 'Reading the brand', ideas: 'Finding ideas',
  script: 'Writing the script', prompt: 'Writing the picture description', image: 'Making the picture', pictures: 'Making pictures', voice: 'Recording the voice', music: 'Making music', captions: 'Timing the captions',
  clips_plan: 'Planning AI video', clips: 'Filming AI video', edit: 'Editing the ad',
};
export type Machine = {
  gpu: { name: string; usedMb: number; totalMb: number; load: number; temperature: number } | null;
  ram: { free: number; total: number };
  disk: { free: number; total: number } | null;
  workerOn: boolean;
  /** Which build of the website is serving. A new one means the page should load again. */
  build: string;
  queue: { adId: string; title: string; step: string; model: string; status: string; progress: string | null }[];
  models: { name: string; job: string; needsMb: number; installed: boolean; bytes: number }[];
};
