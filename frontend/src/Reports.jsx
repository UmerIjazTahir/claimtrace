import Crud from "./Crud";

export default function Reports() {
    return (
        <Crud
            title="My Reports"
            path="/reports"
            parent={{ key: "article_id", path: "/articles", label: "title", placeholder: "Select an article" }}
            fields={[
                { name: "summary", rows: 4, placeholder: "Summary (at least 10 characters)" },
                { name: "status", options: ["draft", "final"] },
            ]}
            filterField="status"
            heading="article_title"
            details={["summary"]}
        />
    );
}