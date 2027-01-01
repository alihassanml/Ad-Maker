export const bad = (error: string, status = 400) => Response.json({ error }, { status });

/** Only our own page may change something, not another website that is open in the browser. */
export function foreign(req: Request) {
  const origin = req.headers.get('origin');
  return !!origin && origin !== `http://${req.headers.get('host')}`;
}
