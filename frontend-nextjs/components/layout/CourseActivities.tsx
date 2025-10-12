"use client";

import {
    BookOpenText,
    LayoutDashboard,
    MessageSquareText,
    ShieldQuestionMark,
    Upload,
    WalletCards,
} from "lucide-react";
import { Separator } from "@/components/ui/separator";
import {
    SidebarGroup,
    SidebarMenu,
    SidebarMenuButton,
    SidebarMenuItem,
} from "@/components/ui/sidebar";
import Link from "next/link";
import { useCourseStore } from "@/store/courseStore";

const CourseActivities = () => {
    const { selectedCourse } = useCourseStore();

    const courseId = selectedCourse?.id;
    const courseName = selectedCourse?.name;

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
                <Separator className="my-2 h-px" />
                {/* TODO: Use a pure component here to hold the selected course */}
                <p>{courseName}</p>
                {/* TODO: put this in an array map through */}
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
                    <SidebarMenuButton asChild>
                        <Link href={`/courses/${courseId}/uploaddocuments`}>
                            <Upload />
                            <span>{"Upload Documents"}</span>
                        </Link>
                    </SidebarMenuButton>
                </SidebarMenuItem>
            </SidebarMenu>
        </SidebarGroup>
    );
};

export default CourseActivities;
