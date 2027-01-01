import Link from 'next/link';

export default function NotFound() {
  return (
    <main className="min-w-0 overflow-y-auto">
      <div className="page-body">
        <h1 className="text-3xl">This ad was not found</h1>
        <p className="note">It may still be in progress, or its folder was moved.</p>
        <p className="note"><Link href="/gallery" className="underline">Back to gallery</Link></p>
      </div>
    </main>
  );
}
