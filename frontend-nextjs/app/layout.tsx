import type { Metadata } from 'next';
import { Geist, Geist_Mono } from 'next/font/google';
import './globals.css';
import Header from '@/components/topbar/header';
import Sidebar from '@/components/sidebar/sidebar';

const geistSans = Geist({
   variable: '--font-geist-sans',
   subsets: ['latin'],
});

const geistMono = Geist_Mono({
   variable: '--font-geist-mono',
   subsets: ['latin'],
});

export const metadata: Metadata = {
   title: 'Study Notes AI',
   description:
      'The Study Notes AI platform is designed to help students who struggle to find meaningful and accurate answers to their questions.',
};

export default function RootLayout({
   children,
}: Readonly<{
   children: React.ReactNode;
}>) {
   return (
      <html lang="en" className="dark">
         <body
            className={`${geistSans.variable} ${geistMono.variable} antialiased`}
         >
            <Header />
            <Sidebar />
            {children}
         </body>
      </html>
   );
}
