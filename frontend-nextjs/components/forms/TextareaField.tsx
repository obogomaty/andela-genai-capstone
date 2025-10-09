"use client";

const TextareaField = ({
    name,
    label,
    placeholder,
    register,
    validation,
    error,
}: TextareaFieldProps) => {
    return (
        <div className="flex flex-col space-y-1">
            {label && (
                <label
                    htmlFor={name}
                    className="text-sm font-medium text-gray-700"
                >
                    {label}
                </label>
            )}
            <textarea
                id={name}
                {...register(name, validation)}
                placeholder={placeholder}
                autoComplete="off"
                rows={4}
                className="border border-gray-300 rounded-lg px-3 py-2 focus:outline-none  focus:!border-yellow-500 focus:ring-0"
            ></textarea>
            {error && (
                <span className="text-red-500 text-sm mt-1">
                    {error.message}
                </span>
            )}
        </div>
    );
};

export default TextareaField;
