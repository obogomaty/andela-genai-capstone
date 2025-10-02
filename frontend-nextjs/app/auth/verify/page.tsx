"use client";

import { useSearchParams, } from "next/navigation";

import VerifyToken from "@/components/auth/VerifyToken";

export default function VerifyPage() {
    const searchParams = useSearchParams();
    const token = searchParams?.get("token");

    return <VerifyToken token={token ?? ''} />;
}
