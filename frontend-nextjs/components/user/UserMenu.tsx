"use client";

import { useState } from "react";
import {
    DropdownMenu,
    DropdownMenuTrigger,
    DropdownMenuContent,
    DropdownMenuItem,
    DropdownMenuSeparator,
} from "@/components/ui/dropdown-menu";
import { User, Settings, Moon, LogOut } from "lucide-react";
import DarkModeDialog from "@/components/user/DarkModeDialog";
import { getInitials } from "@/utils/get-initials";
import { useAuth } from "@/context/AuthContext";

const UserMenu = () => {
    const [open, setOpen] = useState(false);
    const [dialogOpen, setDialogOpen] = useState(false);
    const { logout } = useAuth();

    return (
        <>
            <DropdownMenu open={open} onOpenChange={setOpen}>
                <DropdownMenuTrigger
                    asChild
                    onMouseEnter={() => setOpen(true)}
                    onMouseLeave={() => setOpen(false)}
                >
                    <div className="bg-purple-700 text-white rounded-full w-8 h-8 flex items-center justify-center font-semibold cursor-pointer">
                        {getInitials("John Doe")}
                    </div>
                </DropdownMenuTrigger>

                <DropdownMenuContent
                    align="end"
                    onMouseEnter={() => setOpen(true)}
                    onMouseLeave={() => setOpen(false)}
                    className="w-52"
                >
                    <DropdownMenuItem className="flex items-center gap-2">
                        <User className="w-4 h-4 text-gray-600" />
                        Your Profile
                    </DropdownMenuItem>

                    <DropdownMenuItem className="flex items-center gap-2">
                        <Settings className="w-4 h-4 text-gray-600" />
                        Settings
                    </DropdownMenuItem>

                    <DropdownMenuItem
                        className="flex items-center gap-2"
                        onClick={() => setDialogOpen(true)}
                    >
                        <Moon className="w-4 h-4 text-gray-600" />
                        Dark Mode
                    </DropdownMenuItem>

                    <DropdownMenuSeparator />

                    <DropdownMenuItem
                        className="flex items-center gap-2"
                        onClick={logout}
                    >
                        <LogOut className="w-4 h-4 text-gray-600" />
                        Log Out
                    </DropdownMenuItem>
                </DropdownMenuContent>
            </DropdownMenu>
            <DarkModeDialog open={dialogOpen} onOpenChange={setDialogOpen} />
        </>
    );
};

export default UserMenu;
