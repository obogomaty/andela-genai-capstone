"use client";

import { useEffect, useState } from "react";
import { Moon, Sun } from "lucide-react";
import {
    Dialog,
    DialogContent,
    DialogDescription,
    DialogHeader,
    DialogTitle,
} from "@/components/ui/dialog";
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";
import { getLocalStorage, setLocalStorage } from "@/utils/localStorage";
import { LOCAL_STORAGE_THEME } from "@/lib/constants";

const DarkModeDialog = ({
    open,
    onOpenChange,
}: {
    open: boolean;
    onOpenChange: (value: boolean) => void;
}) => {
    const [isDarkMode, setIsDarkMode] = useState(false);

    /* NOTE: The functionality is a good candidate to go to provider and values in global state  */

    useEffect(() => {
        const storedTheme = getLocalStorage(LOCAL_STORAGE_THEME);
        if (storedTheme === "dark") {
            setIsDarkMode(true);
            document.documentElement.classList.add("dark");
        }
    }, []);

    const toggleTheme = (checked: boolean) => {
        setIsDarkMode(checked);
        if (checked) {
            document.documentElement.classList.add("dark");
            setLocalStorage(LOCAL_STORAGE_THEME, "dark");
        } else {
            document.documentElement.classList.remove("dark");
            setLocalStorage(LOCAL_STORAGE_THEME, "light");
        }
    };

    return (
        <Dialog open={open} onOpenChange={onOpenChange}>
            <DialogContent className="sm:max-w-md">
                <DialogHeader>
                    <DialogTitle>Appearance</DialogTitle>
                    <DialogDescription>
                        Choose between light and dark mode for a better viewing
                        experience.
                    </DialogDescription>
                </DialogHeader>

                <div className="flex items-center justify-between mt-4 p-4 border rounded-lg">
                    <div className="flex items-center gap-2">
                        {isDarkMode ? (
                            <Moon className="w-5 h-5 text-purple-600" />
                        ) : (
                            <Sun className="w-5 h-5 text-yellow-500" />
                        )}
                        <Label
                            htmlFor="theme-toggle"
                            className="text-sm font-medium"
                        >
                            {isDarkMode ? "Dark Mode" : "Light Mode"}
                        </Label>
                    </div>

                    <Switch
                        id="theme-toggle"
                        checked={isDarkMode}
                        onCheckedChange={toggleTheme}
                    />
                </div>
            </DialogContent>
        </Dialog>
    );
};

export default DarkModeDialog;
