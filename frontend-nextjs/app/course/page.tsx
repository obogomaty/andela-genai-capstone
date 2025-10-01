import Loader from "@/components/common/Loader";

const CoursePage = () => {
    return (
        <div>
            CoursePage
            <Loader
                size={80}
                color="bg-indigo-600"
                pulseColor="bg-indigo-400"
                fullscreen
                message="Fetching your study data..."
            />
        </div>
    );
};

export default CoursePage;
