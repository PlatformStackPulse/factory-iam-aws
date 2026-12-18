# IAM factory architecture

## C4 container view

The unit of execution is one **account × YAML input**. The sample inventory selects nine inputs in dev and one in staging. The workflow therefore creates ten plan jobs, with up to four running at once.

```mermaid
flowchart TB
    team["Service team / platform engineer"]
    reviewer["Deployment reviewer"]
    repo["Git repository<br/>accounts.yml and inputs/*.yml"]
    subgraph factory["factory-iam-aws"]
        pipeline["GitHub Actions workflow<br/>Discover targets, fan out jobs, summarize results"]
        cell["Terraform CLI on a job runner<br/>Run terraform/ for one account and input"]
    end
    sts["AWS STS<br/>Target account deployment roles"]
    storage[("Amazon S3<br/>State, locks, saved plans and review text")]
    iam["AWS IAM<br/>Target account"]
    team -->|Changes YAML| repo
    repo -->|Inventory and selected inputs| pipeline
    pipeline -->|Run plan or approved apply| cell
    pipeline -->|Exchange GitHub OIDC token for credentials| sts
    reviewer -->|Approve changed target in GitHub environment| pipeline
    storage -->|Provide private plan for review| reviewer
    cell <-->|Read and update target state and lock| storage
    pipeline <-->|Save and retrieve plan artifacts| storage
    cell -->|Read during plan, provision during apply| iam
```

Each account uses a global IAM workspace. The input name is part of the backend key, so two inputs in the same account have separate state. A failed plan blocks the apply matrix. Only changed targets with an apply request proceed to the environment gate. [Inventory](../accounts.yml) · [Workflow](../.github/workflows/factory-iam-aws.yml) · [Backend and credentials](../.github/actions/prepare/action.yml)

## C4 component view

Inside one Terraform run, the cell calls three pinned molecules. Each role or group entry defaults to enabled. The cell skips disabled entries and instantiates the service-linked molecule once when any linked roles are enabled.

```mermaid
flowchart LR
    yaml["One selected input<br/>inputs/*.yml"]
    subgraph cell["IAM cell · terraform/"]
        load["locals.tf<br/>Decode YAML and build label context"]
        role["module.role<br/>One per enabled role"]
        linked["module.service_linked<br/>One per nonempty set"]
        grp["module.group<br/>One per enabled group"]
        load -->|service_roles, federated_roles, cross_account_roles| role
        load -->|service_linked_roles| linked
        load -->|groups| grp
    end
    yaml --> load
    subgraph molecules["Independent molecule repositories"]
        rm["tf-molecule-iam-service-role-aws<br/>Build trust and permissions from the entry"]
        lm["tf-molecule-iam-service-linked-roles-aws<br/>Iterate over AWS service names"]
        gm["tf-molecule-iam-group-membership-aws<br/>Wire membership and policies to a group"]
    end
    role --> rm
    linked --> lm
    grp --> gm
    subgraph atoms["Atoms · each manages one AWS resource"]
        ra["IAM role · managed policy · role-policy attachment<br/>EC2 definitions also get an instance profile"]
        la["IAM service-linked role"]
        ga["IAM group · group membership<br/>Group-policy attachment per policy ARN"]
    end
    rm --> ra
    lm --> la
    gm --> ga
    classDef federation fill:#edf4ff,stroke:#3265a8,color:#142d50
    class role,rm,ra federation
```

**Federation example.** The input `federated-github.yml` declares `federated_roles.release-reader`. The cell passes that entry to `module.role["release-reader"]`. The molecule generates OIDC trust for the registered provider, audience and exact GitHub subject. Three atoms then create the IAM role, its S3 read policy and the attachment. The identity provider already exists in the target account. The pipeline uses a separate deployment role to perform the apply. [YAML input](../inputs/federated-github.yml) · [Cell composition](../terraform/main.tf)

The cell returns `role_arns` for all four role types and `group_arns` for groups, keyed by the names in the YAML input. [Cell outputs](../terraform/outputs.tf)
