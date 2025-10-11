import { toast } from "sonner";
import { useForm } from "react-hook-form";
import { useRouter } from "next/navigation";

import { courseService } from "@/services/course";
import { useAuth } from "@/context/AuthContext";
import { Button } from "@/components/ui/button";
import InputField from "@/components/forms/InputField";
import SelectField from "@/components/forms/SelectField";
import TextareaField from "@/components/forms/TextareaField";
import { EDUCATIONAL_LEVELS } from "@/lib/constants";

const CreateCourseForm = ({ onSuccess }: { onSuccess?: () => void }) => {
    const router = useRouter();
    const { user } = useAuth();

    const {
        register,
        handleSubmit,
        reset,
        control,
        formState: { errors, isSubmitting },
    } = useForm<CourseFormData>({
        defaultValues: {
            name: "",
            educational_level: "",
            description: "",
            user_id: "",
        },
        mode: "onBlur",
    });

    const onSubmit = async (data: CourseFormData) => {
        try {
            const payload = { ...data, user_id: user?.id || "1" };
            const res = await courseService.createCourse(payload);

            toast.success("Course created successfully!");
            reset();
            onSuccess?.();
            router.push(`/courses/${res.id}`);
        } catch (error) {
            console.log(error);
            // handleAPIError(error);
        }
    };

    return (
        <div className="space-y-4">
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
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

                <Button
                    type="submit"
                    disabled={isSubmitting}
                    className="w-full"
                >
                    {isSubmitting ? "Creating Course..." : "Create Course"}
                </Button>
            </form>
        </div>
    );
};

export default CreateCourseForm;
