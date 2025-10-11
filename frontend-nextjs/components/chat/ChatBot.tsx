"use client";
import { useState } from "react";

import { chatService } from "@/services/chat";
import TypingIndicator from "@/components/chat/TypingIndicator";
import ChatMessages from "@/components/chat/ChatMessages";
import ChatInput from "@/components/chat/ChatInput";
import { useCourseStore } from "@/store/courseStore";

const ChatBot = () => {
    const [messages, setMessages] = useState<Message[]>([]);
    const [isBotTyping, setIsBotTyping] = useState(false);
    const [error, setError] = useState("");
    const { selectedCourse } = useCourseStore();

    /* TODO: Revisit and enhance chats */

    const onSubmit = async (prompt: ChatFormData) => {
        setMessages((prev) => [
            ...prev,
            { content: prompt.message, role: "learner" },
        ]);
        setIsBotTyping(true);
        setError("");

        try {
            const message = {
                ...prompt,
                course_id: selectedCourse?.id,
            };

            const res = await chatService(message);

            if (!res) return;
            // TODO: Remove this console.log
            console.log("API Response:", res);
            setMessages((prev) => [
                ...prev,
                { content: res.response, role: "bot" },
            ]);
        } catch (error: any) {
            // TODO: In future, we log these errors in a service like Sentry - Telemetry
            setError(error.message);
        } finally {
            setIsBotTyping(false);
        }
    };

    return (
        <div className="flex flex-col h-full">
            <div className="flex flex-col flex-1 gap-3 my-10 px-4 overflow-auto">
                <ChatMessages messages={messages} />
                {isBotTyping && <TypingIndicator />}
                {error && <p className="text-red-500">{error}</p>}
            </div>
            <ChatInput onSubmit={onSubmit} />
        </div>
    );
};

export default ChatBot;
