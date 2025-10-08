'use client';

import * as React from 'react';
import Link from 'next/link';
import {
   FaBars,
   FaTimes,
   FaRegStickyNote,
   FaRegListAlt,
   FaPen,
} from 'react-icons/fa';
import { cn } from '@/lib/utils';

const Sidebar: React.FC = () => {
   const [open, setOpen] = React.useState<boolean>(false);

   const items = [
      {
         href: '/activities/flashcards',
         label: 'Flash Cards',
         Icon: FaRegStickyNote,
      },
      {
         href: '/activities/mcq',
         label: 'Multiple-Choice Questions',
         Icon: FaRegListAlt,
      },
      {
         href: '/activities/fill-in-the-blanks',
         label: 'Fill in the Blanks',
         Icon: FaPen,
      },
   ];

   return (
      <>
         {/* Hamburger button - fixed so available on every page */}
         <button
            aria-label={open ? 'Close sidebar' : 'Open sidebar'}
            onClick={() => setOpen((s) => !s)}
            className="fixed left-3 top-3 z-50 inline-flex h-10 w-10 items-center justify-center rounded-md bg-[#0f1724] text-white hover:bg-white/6 focus:outline-none"
         >
            {open ? (
               <FaTimes className="size-4" />
            ) : (
               <FaBars className="size-4" />
            )}
         </button>

         {/* Overlay */}
         <div
            onClick={() => setOpen(false)}
            className={cn(
               'fixed inset-0 bg-black/40 z-40 transition-opacity',
               open
                  ? 'opacity-100 pointer-events-auto'
                  : 'opacity-0 pointer-events-none'
            )}
         />

         {/* Sidebar panel */}
         <aside
            className={cn(
               'fixed left-0 top-0 z-50 h-full w-64 max-w-full transform bg-[#0f1724] border-r border-[#1f2937] text-white transition-transform',
               open ? 'translate-x-0' : '-translate-x-72'
            )}
            aria-hidden={!open}
         >
            <div className="flex h-14 items-center justify-between px-4">
               <div className="flex items-center gap-3">
                  <div className="h-8 w-8 rounded-md bg-gradient-to-br from-primary to-indigo-600 flex items-center justify-center text-white font-bold">
                     S
                  </div>
                  <div className="hidden md:block">
                     <span className="font-semibold">Study Notes</span>
                  </div>
               </div>
               <button
                  aria-label="Close sidebar"
                  onClick={() => setOpen(false)}
                  className="inline-flex h-9 w-9 items-center justify-center rounded-md hover:bg-white/6"
               >
                  <FaTimes />
               </button>
            </div>

            <nav className="mt-4 flex flex-col gap-1 px-2">
               {items.map((it) => (
                  <Link
                     key={it.href}
                     href={it.href}
                     onClick={() => setOpen(false)}
                     className="flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium hover:bg-white/6"
                  >
                     {it.Icon ? <it.Icon className="size-4" /> : null}
                     <span className="leading-none">{it.label}</span>
                  </Link>
               ))}
            </nav>

            <div className="mt-auto px-4 py-6">
               <div className="text-xs text-white/70">Quick actions</div>
               <div className="mt-3 flex gap-2">
                  <Link
                     href="/courses"
                     className="rounded-md bg-white/6 px-3 py-1 text-sm"
                     onClick={() => setOpen(false)}
                  >
                     Courses
                  </Link>
                  <Link
                     href="/chat"
                     className="rounded-md bg-white/6 px-3 py-1 text-sm"
                     onClick={() => setOpen(false)}
                  >
                     Chat
                  </Link>
               </div>
            </div>
         </aside>
      </>
   );
};

export default Sidebar;
