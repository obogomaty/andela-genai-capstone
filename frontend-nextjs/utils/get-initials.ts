export const getInitials = (name: string = "SA"): string => {
    const trimmedName = name.trim();
    if (!trimmedName) {
        return "SN";
    }
    const initials = trimmedName
        .split(/\s+/)
        .map((word) => word.charAt(0).toUpperCase())
        .join("");
    return initials;
};
