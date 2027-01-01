import type { Metadata } from 'next';
import type { ReactNode } from 'react';
import Sidebar from './sidebar';
import './globals.css';

export const metadata: Metadata = { title: 'Ad Maker', description: 'Make video ads on your own PC' };

export default function Layout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="grid h-dvh grid-cols-[14rem_minmax(0,1fr)] max-sm:grid-cols-1 max-sm:grid-rows-[auto_minmax(0,1fr)]">
          <Sidebar />
          {children}
        </div>
      </body>
    </html>
  );
}
