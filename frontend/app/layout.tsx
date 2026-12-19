import type { Metadata, Viewport } from 'next';
import { Barlow_Semi_Condensed, Geist_Mono, Host_Grotesk, Noto_Sans_Devanagari } from 'next/font/google';
import './globals.css';
import { Providers } from './providers';
import Navbar from '@/components/common/Navbar';
import Footer from '@/components/common/Footer';
import { prefsScript } from '@/lib/prefsScript';

const grotesk = Host_Grotesk({ subsets: ['latin'], variable: '--font-sans', display: 'swap' });
const mono = Geist_Mono({ subsets: ['latin'], variable: '--font-mono', display: 'swap' });
const barlow = Barlow_Semi_Condensed({ subsets: ['latin'], weight: '600', variable: '--font-plate', display: 'swap' });
// Fetched by the browser only when Hindi text is on the page
const hindi = Noto_Sans_Devanagari({ subsets: ['devanagari'], variable: '--font-hindi', display: 'swap', preload: false });

export const metadata: Metadata = {
  title: 'ClearCar: Check a Used Car Before You Buy in India',
  description: 'Vehicle history, AI damage scan, price check & negotiation script. All in one report.',
  keywords: 'used car, car inspection, vehicle history, RTO check, car price, India',
};

export const viewport: Viewport = { themeColor: '#000000' };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html
      lang="en"
      suppressHydrationWarning // the script below sets data-motion
      className={`${grotesk.variable} ${mono.variable} ${barlow.variable} ${hindi.variable}`}
    >
      <head>
        <script dangerouslySetInnerHTML={{ __html: prefsScript }} />
      </head>
      <body className="font-sans antialiased">
        <a href="#main" className="print:hidden fixed left-4 top-4 z-50 -translate-y-24 rounded-full bg-white px-5 py-3 text-black focus:translate-y-0">
          Skip to content
        </a>
        <Providers>
          <div className="relative flex min-h-screen flex-col overflow-x-clip">
            <Navbar />
            <main id="main" className="flex-1">{children}</main>
            <Footer />
          </div>
        </Providers>
      </body>
    </html>
  );
}
