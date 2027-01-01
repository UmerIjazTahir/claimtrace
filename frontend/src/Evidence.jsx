import Crud from "./Crud";

export default function Evidence() {
    return (
        <Crud
            title="My Evidence"
            path="/evidence"
            parent={{ key: "claim_id", path: "/claims", label: "text", placeholder: "Select a claim" }}
            fields={[
                { name: "source_url", rows: 1, placeholder: "Source URL (https://...)" },
                { name: "passage", rows: 4, placeholder: "Evidence passage" },
                { name: "stance", options: ["supports", "contradicts"] },
            ]}
            filterField="stance"
            heading="claim_text"
            details={["passage", "source_url"]}
        />
    );
}