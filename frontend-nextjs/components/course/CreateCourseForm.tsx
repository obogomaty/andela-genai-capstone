import { useForm } from "react-hook-form";
import { useRouter } from "next/navigation";

import { courseService } from "@/services/course";
import { Button } from "@/components/ui/button";
import InputField from "@/components/forms/InputField";
import SelectField from "@/components/forms/SelectField";
import TextareaField from "@/components/forms/TextareaField";
import { EDUCATIONAL_LEVELS } from "@/lib/constants";

export type CreateCourseFormProps = {
    initialData?: CourseFormData;
    onSuccess?: () => void;
    onCancel?: () => void;
    onSubmit?: (data: CourseFormData) => Promise<void>;
};

const CreateCourseForm = ({
    initialData,
    onSuccess,
    onCancel,
    onSubmit,
}: CreateCourseFormProps) => {
    const router = useRouter();

    const {
        register,
        handleSubmit,
        reset,
        control,
        formState: { errors, isSubmitting },
    } = useForm<CourseFormData>({
        defaultValues: initialData || {
            name: "",
            educational_level: "",
            description: "",
        },
        mode: "onBlur",
    });

    const handleFormSubmit = async (data: CourseFormData) => {
        try {
            const payload = {
                name: data.name || "",
                educational_level: data.educational_level || "",
                description: data.description || "",
            };

            if (onSubmit) {
                await onSubmit(payload);
            } else {
                const res = await courseService.createCourse(payload);
                router.push(`/courses/${res.id}`);
            }

            reset();
            onSuccess?.();
        } catch (error) {
            console.error(error);
        }
    };

    return (
        <div className="space-y-4">
            <form
                onSubmit={handleSubmit(handleFormSubmit)}
                className="space-y-4"
            >
                <InputField
                    name="name"
                    label="Course Name"
                    register={register}
                    placeholder="Enter course name"
                    validation={{
                        required: "Course name is required",
                        minLength: {
                            value: 3,
                            message: "At least 3 characters",
                        },
                    }}
                    error={errors.name}
                />

                <SelectField
                    name="educational_level"
                    label="Educational Level"
                    options={EDUCATIONAL_LEVELS}
                    control={control}
                    required
                    placeholder="Select educational level"
                    error={errors.educational_level}
                />

                <TextareaField
                    name="description"
                    label="Course Description"
                    register={register}
                    placeholder="Enter course description"
                />

                <div className="flex justify-end gap-2">
                    {onCancel && (
                        <Button
                            type="button"
                            variant="outline"
                            onClick={onCancel}
                            disabled={isSubmitting}
                        >
                            Cancel
                        </Button>
                    )}
                    <Button type="submit" disabled={isSubmitting}>
                        {isSubmitting
                            ? onSubmit
                                ? "Updating..."
                                : "Creating..."
                            : onSubmit
                              ? "Update Course"
                              : "Create Course"}
                    </Button>
                </div>
            </form>
        </div>
    );
};

export default CreateCourseForm;
