export const NAV_ITEMS: { href: string; label: string }[] = [
    { href: "/", label: "Dashboard" },
    { href: "/courses/:id/chat", label: "Chat" },
    { href: "/courses", label: "Courses" },
    { href: "/flashcards", label: "Flashcards" },
    { href: "/profile", label: "Profile" },
];

export const EDUCATIONAL_LEVELS = [
    { value: "Primary", label: "Primary" },
    { value: "Secondary", label: "Secondary" },
    { value: "High School", label: "High School" },
    { value: "Undergraduate", label: "Undergraduate" },
    { value: "Postgraduate", label: "Postgraduate" },
    { value: "General", label: "General" },
];

export const COURSE_COLORS = [
    "bg-blue-500",
    "bg-red-500",
    "bg-green-500",
    "bg-yellow-500",
    "bg-purple-500",
    "bg-pink-500",
    "bg-indigo-500",
    "bg-gray-500",
];

const SNAI = "SNAI:";

export const LOCAL_STORAGE_USER = `${SNAI}user`;
export const LOCAL_STORAGE_CONFIG = `${SNAI}AppConfig`;
export const LOCAL_STORAGE_TOKEN = `${SNAI}accessToken`;

export const LOCAL_STORAGE_THEME = `${SNAI}Theme`;

export const appName = "StudyNotes AI";
