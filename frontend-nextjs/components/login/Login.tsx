"use client";
import Image from "next/image";

import { useActionState } from "react";
import { ArrowRight } from "lucide-react";

import { cn } from "@/lib/utils";

import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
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
            <Card className="overflow-hidden p-0">
                <CardContent className="grid p-0 md:grid-cols-2">
                    <form className="p-6 md:p-8" action={formAction}>
                        <div className="flex flex-col gap-6 my-20">
                            <div className="flex flex-col items-center text-center">
                                <h1 className="text-2xl font-bold">
                                    STUDY NOTES AI
                                </h1>
                                <p className="text-muted-foreground text-balance">
                                    See how students raise their grades
                                </p>
                            </div>
                            <div className="grid gap-3">
                                <Label htmlFor="email">Email</Label>
                                <Input
                                    id="email"
                                    type="email"
                                    name="email"
                                    placeholder="user@example.com"
                                    defaultValue={
                                        formState?.formData?.email ?? ""
                                    }
                                    required
                                />
                                {zodErrors && (
                                    <p className="text-red-500">{zodErrors}</p>
                                )}
                            </div>

                            <Button type="submit" className="w-full">
                                Continue <ArrowRight />
                            </Button>
                            {apiErrors && (
                                <p className="text-red-500">{apiErrors}</p>
                            )}
                            {successMessage && (
                                <p className="text-green-500">
                                    {successMessage}
                                </p>
                            )}
                        </div>
                    </form>
                    <div className="bg-muted relative hidden md:block">
                        <Image
                            width={1000}
                            height={1000}
                            src="/auth-login.jpg"
                            alt="Image"
                            className="absolute inset-0 h-full w-full object-cover"
                        />
                    </div>
                </CardContent>
            </Card>
            <div className="text-muted-foreground *:[a]:hover:text-primary text-center text-xs text-balance *:[a]:underline *:[a]:underline-offset-4">
                By clicking continue, you agree to our{" "}
                <a href="#">Terms of Service</a> and{" "}
                <a href="#">Privacy Policy</a>.
            </div>
        </div>
    );
}
