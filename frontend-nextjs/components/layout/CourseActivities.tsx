"use client";

import {
    BookOpenText,
    LayoutDashboard,
    MessageSquareText,
    ShieldQuestionMark,
    WalletCards,
} from "lucide-react";

import {
    SidebarGroup,
    SidebarMenu,
    SidebarMenuButton,
    SidebarMenuItem,
} from "@/components/ui/sidebar";
import Link from "next/link";
import { Separator } from "@radix-ui/react-separator";

const CourseActivities = () => {
    const courseId = "123"; //TODO: Replace with actual course ID from props or context
    return (
        <SidebarGroup className="group-data-[collapsible=icon]:hidden">
            <SidebarMenu>
                <SidebarMenuItem>
                    <SidebarMenuButton asChild>
                        <Link href={"/dashboard"}>
                            <LayoutDashboard />
                            <span>{"Dashboard"}</span>
                        </Link>
                    </SidebarMenuButton>
                    <SidebarMenuButton asChild>
                        <Link href={"/courses"}>
                            <BookOpenText />
                            <span>{"My Courses"}</span>
                        </Link>
                    </SidebarMenuButton>
                </SidebarMenuItem>
                <Separator className="my-2 h-px bg-muted" />
                <SidebarMenuItem>
                    <SidebarMenuButton asChild>
                        <Link href={`/courses/${courseId}/chat`}>
                            <MessageSquareText />
                            <span>{"Chat"}</span>
                        </Link>
                    </SidebarMenuButton>
                    <SidebarMenuButton asChild>
                        <Link href={`/courses/${courseId}/flashcards`}>
                            <WalletCards />
                            <span>{"FlashCards"}</span>
                        </Link>
                    </SidebarMenuButton>
                    <SidebarMenuButton asChild>
                        <Link href={`/courses/${courseId}/mcqs`}>
                            <ShieldQuestionMark />
                            <span>{"MCQs"}</span>
                        </Link>
                    </SidebarMenuButton>
                </SidebarMenuItem>
            </SidebarMenu>
        </SidebarGroup>
    );
};

export default CourseActivities;
