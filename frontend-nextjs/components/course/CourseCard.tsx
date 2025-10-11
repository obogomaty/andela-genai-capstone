"use client";

import { Card, CardContent } from "@/components/ui/card";
import {
    DropdownMenu,
    DropdownMenuContent,
    DropdownMenuItem,
    DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import {
    MoreVertical,
    Lock,
    Calendar,
    FileText,
    Pencil,
    Trash2,
} from "lucide-react";

export interface CourseCardProps {
    id: string;
    name: string;
    description?: string;
    educational_level: string;
    user_id?: string;
    onEdit?: () => void;
    onDelete?: () => void;
    onClick?: () => void;
}

const CourseCard = ({
    name,
    description = "No description available",
    educational_level,
    onEdit,
    onDelete,
    onClick,
}: CourseCardProps) => {
    const handleActionClick = (e: React.MouseEvent, action?: () => void) => {
        e.stopPropagation();
        action?.();
    };

    const truncateText = (text: string, maxLength: number) => {
        return text.length > maxLength
            ? text.slice(0, maxLength) + "..."
            : text;
    };

    return (
        <Card
            onClick={onClick}
            className="p-4 rounded-2xl cursor-pointer shadow-sm border hover:border-sky-600 hover:shadow-md transition w-full max-w-sm"
        >
            <div className="flex items-start justify-between">
                <div className="flex items-center justify-center w-8 h-8 rounded-full bg-green-100">
                    <FileText className="text-green-700 w-4 h-4" />
                </div>

                <DropdownMenu>
                    <DropdownMenuTrigger asChild>
                        <button
                            className="text-gray-500 hover:text-gray-700"
                            onClick={(e) => e.stopPropagation()} // ✅ prevent dropdown trigger from opening card
                        >
                            <MoreVertical className="w-5 h-5" />
                        </button>
                    </DropdownMenuTrigger>

                    <DropdownMenuContent
                        align="end"
                        className="w-48 rounded-xl shadow-lg"
                    >
                        <DropdownMenuItem
                            onClick={(e) => handleActionClick(e, onEdit)}
                            className="flex items-center gap-2 text-gray-700 hover:text-gray-900 cursor-pointer"
                        >
                            <Pencil className="w-4 h-4 text-purple-700" />
                            <span>Edit Course</span>
                        </DropdownMenuItem>
                        <DropdownMenuItem
                            onClick={(e) => handleActionClick(e, onDelete)}
                            className="flex items-center gap-2 text-red-600 hover:text-red-700 cursor-pointer"
                        >
                            <Trash2 className="w-4 h-4" />
                            <span>Delete Course</span>
                        </DropdownMenuItem>
                    </DropdownMenuContent>
                </DropdownMenu>
            </div>

            <CardContent className="p-0 mt-1">
                <h3 className="font-semibold text-gray-900 dark:text-gray-100">
                    {name}
                </h3>
                <p className="text-sm text-gray-500 dark:text-gray-400">
                    {truncateText(description, 80)}
                </p>

                {/* <div className="flex items-center gap-4 mt-2 text-sm text-gray-500 dark:text-gray-400">
                    <span className="flex items-center gap-1">
                        <Calendar className="w-4 h-4" /> {educational_level}
                    </span>
                    <span className="flex items-center gap-1">
                        <Lock className="w-4 h-4" />
                    </span>
                </div> */}
            </CardContent>
        </Card>
    );
};

export default CourseCard;
