import { Controller } from "react-hook-form";
import {
    Select,
    SelectContent,
    SelectItem,
    SelectTrigger,
    SelectValue,
} from "@/components/ui/select";
import { Label } from "@/components/ui/label";

interface SelectFieldProps {
    name: string;
    label: string;
    placeholder?: string;
    options: { label: string; value: string }[];
    control: any;
    error?: any;
    required?: boolean;
}

const SelectField = ({
    name,
    label,
    placeholder,
    options,
    control,
    error,
    required = false,
}: SelectFieldProps) => {
    return (
        <div className="space-y-2">
            <Label htmlFor={name} className="form-label">
                {label} {required && <span className="text-red-500">*</span>}
            </Label>

            <Controller
                name={name}
                control={control}
                rules={{
                    required: required
                        ? `Please select ${label.toLowerCase()}`
                        : false,
                }}
                render={({ field }) => (
                    <>
                        <Select
                            onValueChange={(value) => {
                                field.onChange(value);
                            }}
                            value={field.value ?? ""}
                        >
                            <SelectTrigger id={name} className="select-trigger">
                                <SelectValue
                                    placeholder={placeholder || "Select option"}
                                />
                            </SelectTrigger>

                            <SelectContent>
                                {options.map((option) => (
                                    <SelectItem
                                        key={option.value}
                                        value={option.value}
                                    >
                                        {option.label}
                                    </SelectItem>
                                ))}
                            </SelectContent>
                        </Select>

                        {error && (
                            <p className="text-sm text-red-500 mt-1">
                                {error.message}
                            </p>
                        )}
                    </>
                )}
            />
        </div>
    );
};

export default SelectField;
