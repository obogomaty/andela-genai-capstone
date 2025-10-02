"use client";

import { useActionState } from "react";
import { useRouter } from "next/navigation";

import Loader from "../common/Loader";
import { Input } from "../ui/input";
import { verifyTokenAction } from "@/services/actions";
import { Button } from "../ui/button";

const INITIAL_STATE = {
    zodErrors: null,
    apiErrors: null,
    errorMessage: null,
    successMessage: null,
    formData: null,
};

type tokenProp = {
    token: string;
};

const VerifyToken = ({ token }: tokenProp) => {
    const router = useRouter();
    const [formState, formAction] = useActionState(
        verifyTokenAction,
        INITIAL_STATE
    );

    const apiErrors = formState?.apiErrors?.message;
    const successMessage = formState?.successMessage;

    if (!token) return;

    if (successMessage?.token_type) {
        localStorage.setItem("access_token", successMessage.access_token);

        router.push("/course");
    }

    return (
        <div className="flex flex-col gap-6 my-20">
            <div className="flex flex-col items-center text-center">
                <h1 className="text-2xl font-bold mb-1">
                    Logging in to STUDYNOTE AI
                </h1>
                <p className="text-muted-foreground text-balance"></p>
            </div>
            <div className="grid gap-3">
                <form className="p-6 md:p-8" action={formAction}>
                    {apiErrors && <p className="text-red-500">{apiErrors}</p>}
                    {successMessage && (
                        <div>
                            <p className="text-green-500">{successMessage}</p>
                        </div>
                    )}
                    <Input
                        id="token"
                        type="hidden"
                        name="token"
                        defaultValue={token ?? ""}
                        required
                    />

                    <Button type="submit" className="w-full">
                        Verify Token
                    </Button>
                </form>
                <Loader
                    size={32}
                    color="bg-green-600"
                    pulseColor="bg-green-400"
                    message="Verifying Token..."
                    animate-pulse-slow
                />

                {/* TODO: PUT A LOADER HERE OR FEEDBACK */}
            </div>
        </div>
    );
};

export default VerifyToken;
