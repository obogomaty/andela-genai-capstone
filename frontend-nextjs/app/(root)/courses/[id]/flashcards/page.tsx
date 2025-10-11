"use client";

import { useValidCourseRedirect } from "@/hooks/useValidCourseRedirect";
import ChatBot from "@/components/chat/ChatBot";

const ChatCourse = () => {
    useValidCourseRedirect("flashcards");

    return (
        <div className="h-[calc(100vh-4rem)] w-full">
            {/* Flashcard Page */}
            <ChatBot />
        </div>
    );
};

export default ChatCourse;
