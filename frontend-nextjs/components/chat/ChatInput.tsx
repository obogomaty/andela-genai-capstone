import React, { KeyboardEvent } from "react";
import { FaArrowUp } from "react-icons/fa";
import { useForm } from "react-hook-form";

import { Button } from "@/components/ui/button";

const ChatInput = ({ onSubmit }: ChatInputProps) => {
    const { register, handleSubmit, reset, formState } = useForm<ChatFormData>({
        mode: "onChange",
    });

    const submit = handleSubmit((data) => {
        reset({ message: "" });
        onSubmit(data);
    });

    const handleKeyDown = (e: KeyboardEvent<HTMLFormElement>) => {
        if (e.key === "Enter" && !e.shiftKey) {
            submit();
            e.preventDefault();
        }
    };

    return (
        <form
            onSubmit={submit}
            onKeyDown={handleKeyDown}
            className="sticky bottom-5 flex items-center w-full max-w-3xl mx-auto bg-gray-50 dark:bg-gray-800 border border-gray-300 dark:border-gray-700 shadow-md rounded-full px-4 py-2 transition-all duration-200"
        >
            <textarea
                {...register("message", {
                    required: true,
                    validate: (value) => value.trim().length > 0,
                })}
                className="flex-1 bg-transparent text-gray-900 dark:text-gray-100 placeholder-gray-500 px-3 py-2 resize-none focus:outline-none focus:ring-0 text-sm leading-6"
                placeholder="Ask anything about this course"
                maxLength={1000}
                rows={1}
                autoFocus
                autoComplete="off"
            />
            <Button
                type="submit"
                disabled={!formState.isValid}
                className="flex items-center justify-center w-9 h-9 rounded-full bg-sky-500 hover:bg-sky-600 text-white shadow-sm hover:shadow-md transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed"
            >
                <FaArrowUp />
            </Button>
        </form>
    );
};

export default ChatInput;
