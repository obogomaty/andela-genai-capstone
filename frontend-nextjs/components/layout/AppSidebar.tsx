"use client";

import * as React from "react";

import CourseActivities from "@/components/layout/CourseActivities";
import AppName from "@/components/layout/AppName";
import {
    Sidebar,
    SidebarContent,
    SidebarHeader,
    SidebarRail,
} from "@/components/ui/sidebar";

export function AppSidebar({ ...props }: React.ComponentProps<typeof Sidebar>) {
    return (
        <Sidebar collapsible="icon" {...props}>
            <SidebarHeader>
                <AppName />
            </SidebarHeader>
            <SidebarContent>
                <CourseActivities />
            </SidebarContent>
            <SidebarRail />
        </Sidebar>
    );
}
