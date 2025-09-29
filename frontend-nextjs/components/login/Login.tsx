"use client";
import { useActionState } from "react";
import { GalleryVerticalEnd } from "lucide-react";

import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { loginAction } from "@/services/actions";

const INITIAL_STATE = {
    zodErrors: null,
    apiErrors: null,
    errorMessage: null,
    successMessage: null,
    formData: null,
};

export function LoginForm({
    className,
    ...props
}: React.ComponentProps<"div">) {
    const [formState, formAction] = useActionState(loginAction, INITIAL_STATE);

    const zodErrors = formState?.zodErrors;
    const apiErrors = formState?.apiErrors?.message;
    const successMessage = formState?.successMessage;

    return (
        <div className={cn("flex flex-col gap-6", className)} {...props}>
            <form action={formAction}>
                <div className="flex flex-col gap-6">
                    <div className="flex flex-col items-center gap-2">
                        <a
                            href="#"
                            className="flex flex-col items-center gap-2 font-medium"
                        >
                            <div className="flex size-8 items-center justify-center rounded-md">
                                <GalleryVerticalEnd className="size-6" />
                            </div>
                            <span className="sr-only">STUDY NOTES AI.</span>
                        </a>
                        <h1 className="text-xl font-bold">
                            Welcome to STUDY NOTES AI.
                        </h1>
                    </div>
                    <div className="flex flex-col gap-6">
                        <div className="grid gap-3">
                            <Label htmlFor="email">Email</Label>
                            <Input
                                id="email"
                                type="email"
                                name='email'
                                placeholder="user@example.com"
                                defaultValue={formState?.formData?.email ?? ""}
                                required
                            />
                        </div>
                        <Button type="submit" className="w-full">
                            Login
                        </Button>

                        {apiErrors && (
                            <p className="text-red-500">{apiErrors}</p>
                        )}
                        {successMessage && (
                            <p className="text-green-500">{successMessage}</p>
                        )}
                    </div>
                </div>
            </form>
            <div className="text-muted-foreground *:[a]:hover:text-primary text-center text-xs text-balance *:[a]:underline *:[a]:underline-offset-4">
                By clicking continue, you agree to our{" "}
                <a href="#">Terms of Service</a> and{" "}
                <a href="#">Privacy Policy</a>.
            </div>
        </div>
    );
}
