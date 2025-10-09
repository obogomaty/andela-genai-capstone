"use client";

import { createContext, useContext, useState, useEffect } from "react";
import { verifyService } from "@/services/auth";
import { clearTokenFromLocalStorage, getTokenFromLocalStorage } from "@/utils/localStorage";
import { useRouter } from 'next/navigation';

type User = {
    id?: string;
    name?: string;
    email?: string;
};

type AuthContextType = {
    user: User | null;
    accessToken: string | null;
    loading: boolean;
    loginWithToken: (token: string) => Promise<void>;
    logout: () => void;
};

const AuthContext = createContext<AuthContextType>({
    user: null,
    accessToken: null,
    loading: true,
    loginWithToken: async () => {},
    logout: () => {},
});

export const AuthProvider = ({ children }: { children: React.ReactNode }) => {
    const router = useRouter();
    const [user, setUser] = useState<User | null>(null);
    const [accessToken, setAccessToken] = useState<string | null>(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const storedToken = getTokenFromLocalStorage();

        // make a call to fetch user from BE
        const storedUser = localStorage.getItem("user");

        if (storedToken) {
            setAccessToken(storedToken);
            if (storedUser) {
                setUser(JSON.parse(storedUser));
            }
        }
        setLoading(false);
    }, []);

    const loginWithToken = async (loginToken: string) => {
        try {
            setLoading(true);

            const response = await verifyService(loginToken);

            if (!response?.access_token) {
                throw new Error("Invalid verification response");
            }

            const accessToken = response.access_token;

            localStorage.setItem("accessToken", accessToken);
            setAccessToken(accessToken);

            // For now, we'll just set a placeholder user
            const tempUser = { id: "unknown", name: "Authenticated User" };
            setUser(tempUser);
            localStorage.setItem("user", JSON.stringify(tempUser));
        } catch (error) {
            console.error("Error verifying login token:", error);
            logout(); // clear session if something fails
        } finally {
            setLoading(false);
        }
    };

    const logout = () => {
        clearTokenFromLocalStorage();
        localStorage.removeItem("user");
        setAccessToken(null);
        setUser(null);
        router.push("/auth/login");
    };

    return (
        <AuthContext.Provider
            value={{ user, accessToken, loading, loginWithToken, logout }}
        >
            {children}
        </AuthContext.Provider>
    );
};

export const useAuth = () => useContext(AuthContext);
