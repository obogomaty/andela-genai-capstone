"use client";
import ChatBot from "@/components/chat/ChatBot";
import { useValidCourseRedirect } from "@/hooks/useValidCourseRedirect";

const ChatCourse = () => {
    useValidCourseRedirect("chat");

    return (
        <div className="h-[calc(100vh-4rem)] w-full">
            <ChatBot />
        </div>
    );
};

export default ChatCourse;
