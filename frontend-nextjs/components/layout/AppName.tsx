"use client";

import { NotebookPen } from "lucide-react";
import {
    SidebarMenu,
    SidebarMenuButton,
    SidebarMenuItem,
} from "@/components/ui/sidebar";
import { appName } from "@/lib/constants";
import Link from "next/link";

const AppName = () => {
    return (
        <SidebarMenu>
            <SidebarMenuItem>
                <SidebarMenuButton
                    size="lg"
                    className="data-[state=open]:bg-sidebar-accent data-[state=open]:text-sidebar-accent-foreground"
                >
                    <NotebookPen />
                    <div className="grid flex-1 text-left text-sm leading-tight">
                        <Link href={"/dashboard"}>
                            <span className="truncate font-medium">
                                {appName}
                            </span>
                        </Link>
                    </div>
                </SidebarMenuButton>
            </SidebarMenuItem>
        </SidebarMenu>
    );
};

export default AppName;
