"use client";
import { AppSidebar } from "@/components/layout/AppSidebar";

import Header from "@/components/layout/Header";

import { SidebarInset, SidebarProvider } from "@/components/ui/sidebar";

export default function Layout({
    children,
}: Readonly<{
    children: React.ReactNode;
}>) {
    return (
        <SidebarProvider>
            <AppSidebar />
            <SidebarInset>
                <Header />

                <div className="container mx-auto flex flex-1 flex-col gap-4 p-4 pt-10">
                    {children}
                </div>
            </SidebarInset>
        </SidebarProvider>
    );
}
