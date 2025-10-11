export function getRandomTailwindClass(classes: string[]): string {
    if (classes.length === 0) {
        throw new Error("Array cannot be empty");
    }

    const randomIndex = Math.floor(Math.random() * classes.length);
    return classes[randomIndex];
}
