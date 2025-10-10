"use client";

import React from "react";
import Link from "next/link";
import { IconType } from "react-icons";
import { FaBookOpen, FaPencilAlt, FaComments, FaUserCircle } from "react-icons/fa";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";

type NavItem = {
  href: string;
  label: string;
  Icon?: IconType;
};

const nav: NavItem[] = [
  { href: "/courses", label: "Courses", Icon: FaBookOpen },
  { href: "/activities", label: "Learning Activities", Icon: FaPencilAlt },
  { href: "/chat", label: "Chat", Icon: FaComments },
];

export default function Header({ className }: { className?: string }) {
  return (
    <header
      className={cn(
        "w-full bg-[#0f1724] border-b border-[#1f2937] text-white",
        "backdrop-blur-sm/5",
        "",
        className
      )}
    >
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex h-14 items-center justify-between">
          {/* Brand */}
          <div className="flex items-center gap-3">
            <Link href="/" className="inline-flex items-center gap-3">
              <div className="h-8 w-8 rounded-md bg-gradient-to-br from-primary to-indigo-600 flex items-center justify-center text-white font-bold">
                S
              </div>
              <div className="hidden md:block">
                <span className="font-semibold">Study Notes</span>
              </div>
            </Link>
          </div>

          {/* Nav */}
          <nav className="hidden md:flex items-center gap-6">
            {nav.map((n) => (
              <Link
                key={n.href}
                href={n.href}
                className={cn(
                  "flex items-center gap-2 rounded-md px-3 py-1 text-sm font-medium transition-colors hover:bg-white/6",
                  "text-white/90"
                )}
              >
                {n.Icon ? <n.Icon className="size-4 opacity-95" /> : null}
                <span className="whitespace-nowrap">{n.label}</span>
              </Link>
            ))}
          </nav>

          {/* Right actions */}
          <div className="flex items-center gap-3">
            <div className="hidden sm:block">
              <Button variant="ghost" size="sm" className="text-white/90">
                Explore
              </Button>
            </div>

            <Link href="/profile" className="inline-flex items-center gap-2 rounded-md px-2 py-1 hover:bg-white/6">
              <FaUserCircle className="size-5" />
              <span className="hidden sm:inline-block text-sm">Profile</span>
            </Link>
          </div>
        </div>
      </div>
    </header>
  );
}
