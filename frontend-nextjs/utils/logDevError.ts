export function logDevError(
    message: string,
    data?: unknown,
    level: "error" | "warn" | "info" = "error"
) {
    if (process.env.NODE_ENV !== "development") return;

    const prefix = `[DEV LOG]`;

    switch (level) {
        case "warn":
            console.warn(prefix, message, data);
            break;
        case "info":
            console.info(prefix, message, data);
            break;
        default:
            console.error(prefix, message, data);
            break;
    }
}
