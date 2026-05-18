# Scalable intelligent document processing using Amazon Bedrock Data Automation

| [Link](https://aws.amazon.com/blogs/machine-learning/scalable-intelligent-document-processing-using-amazon-bedrock-data-automation/) |  [Original Blog link](https://aws.amazon.com/blogs/machine-learning/scalable-intelligent-document-processing-using-amazon-bedrock/) |

---

Intelligent document processing (IDP) is a technology to automate the extraction, analysis, and interpretation of critical information from a wide range of documents. By using advanced machine learning (ML) and natural language processing algorithms, IDP solutions can efficiently extract and process structured data from unstructured text, streamlining document-centric workflows.

When enhanced with generative AI capabilities, IDP enables organizations to transform document workflows through advanced understanding, structured data extraction, and automated classification. Generative AI-powered IDP solutions can better handle the variety of documents that traditional ML models might not have seen before. This technology combination is impactful across multiple industries, including child support services, insurance, healthcare, financial services, and the public sector. Traditional manual processing creates bottlenecks and increases error risk, but by implementing these advanced solutions, organizations can dramatically enhance their document workflow efficiency and information retrieval capabilities. AI-enhanced IDP solutions improve service delivery while reducing administrative burden across diverse document processing scenarios.

This approach to document processing provides scalable, efficient, and high-value document processing that leads to improved productivity, reduced costs, and enhanced decision-making. Enterprises that embrace the power of IDP augmented with generative AI can benefit from increased efficiency, enhanced customer experiences, and accelerated growth.

In this approach, we use the `Anthropic Claude 3 Haiku` model on `Amazon Bedrock` to enhance document processing capabilities. 

### Why do we use `Amazon Bedrock`?
* Amazon Bedrock is a fully managed service that makes foundation models (FMs) from leading artificial intelligence (AI) startups and Amazon available through an API, so you can choose from a wide range of FMs to find the model that is best suited for your use case. 
* With the Amazon Bedrock serverless experience, you can get started quickly, privately customize FMs with your own data, and integrate and deploy them into your applications using the AWS tools without having to manage any infrastructure.

### Why do we use `Anthropic Claude 3 Haiku` model?
* It is the fastest and most affordable model in its intelligence class. 
* It's state-of-the-art vision capabilities and strong performance on industry benchmarks, `Anthropic Claude 3 Haiku` is a versatile solution for a wide range of enterprise applications. 
* By using the advanced natural language processing (NLP) capabilities of this model, our intelligent document processing (IDP) solution can extract valuable data directly from images, eliminating the need for complex postprocessing.

## Scalable and efficient data extraction
* ***Simple prompt-based extraction***
    * It allows you to define the specific data you need to extract from the documents through intuitive prompts.
    * Then our model (`Haiku`), processes the documents and returns the desired information, streamlining the entire workflow.
* ***Handling larger file sizes and multipage documents***
    * For better scalability and flexibility, this solution integrates additional AWS services to handle file sizes beyond the 5 MB limit of our model (`Haiku`).
    * This solution processes PDFs, image and multipage documents with unparralled efficiency.
* NLP capabilities of our model (`Haiku`) helps in extracting the specific data you need without requiring complex postprocessing or parsing the output, thereby simplifies the workflow, efficient document processing - comparing with traditional OCR based solutions.
* This IDP solution incorporates customizable rules, allowing you to define the criteria for invoking a human review - that provides a seamless collaboration between the automated extraction and human expertise, to meet the specific requirements.

## Solution Overview
* This IDP's architecture helps us to process multipage PDF documents or images with a human review.
* This architecture employs fully serverless architecture that uses `Amazon Bedrock Data Automation` along with `AWS Step Functions` and `Amazon Augmented AI (Amazon A2I)` to provide cost-effective scaling for document processing workloads of different sizes.
    * **AWS Step Functions**: A serverless workflow orchestration service from Amazon Web Services that helps coordinate multiple AWS services into automated workflows. It allows developers to design and manage complex business processes using visual workflows, making it easier to handle task sequencing, retries, error handling, and parallel execution in distributed applications.
    * **Amazon Augmented AI (Amazon A2I)** : A service from Amazon Web Services that enables human review of machine learning predictions. It helps integrate human judgment into AI workflows for use cases such as low-confidence predictions, sensitive content moderation, document processing, and quality assurance, ensuring higher accuracy and compliance in ML-driven applications.
    * **Amazon Bedrock Data Automation**: A capability within Amazon Web Services that helps automate the extraction, transformation, and processing of unstructured enterprise data such as documents, images, audio, and videos using generative AI and foundation models. It enables organizations to convert raw content into structured, actionable information that can be used in downstream business workflows, analytics, and AI applications.

* The Step Functions workflow processes multiple document types including multipage PDFs and images using Amazon Bedrock Data Automation - uses various Amazon Bedrock Data Automation blueprints (both standard and custom) within a single project to enable processing of diverse document types such as immunization documents, conveyance tax certificates, child support services enrollment forms, and driver licenses.
* Document processing - a short view:
    * Capable of processing multiple formats: PDF, JPG, PNG, TIFF, DOC, DOCX - single page document or multiple pages documents
        1. For multi-page documents, splits along logical document boundaries.
        2. Matches each document to the appropriate blueprint.
        3. Applies the blueprint’s specific extraction instructions to retrieve information from each document.
        4. Perform normalization, Transformation and validation on extracted data according to the instruction specified in blueprint.
* If a document meets the confidence threshold, the output is sent to an Amazon Simple Storage Service (Amazon S3) bucket and if extracted data falls below the confidence threshold, the document is sent to Amazon A2I for human review.
* Reviewers use the Amazon A2I UI with bounding box highlighting for selected fields to verify the extraction results and upon the completion, the `callback task token` is used to resume the state machine and human-reviewed output is sent to an S3 bucket.
* ***Automated Classification*** - We define the document class name for each custom blueprint created. When processing multiple document types,the system automatically applies the appropriate blueprint based on content analysis, making sure the correct extraction logic is used for each document type.
* ***Data Normalization*** - We use data normalization to make sure downstream systems receive uniformly formatted data. We use both explicit extractions (for clearly stated information visible in the document) and implicit extractions (for information that needs transformation). Like setting standardised format for dates, ID numbers, etc.
* ***Data Transformation*** - We can implemente custom data transformations to align extracted data with specific requirements,which breaks down into structured fields. These structured fields are reused across different scenarios (with specific requirements).
* ***Data Validation*** - ncludes validation rules for maintaining data accuracy and compliance.
    * ***Human-in-the-loop validation*** - In the extraction process, which includes a confidence score and is integrated with a human-in-the-loop process, which helps in normalization applied to the extracted data (like date format discussed in the Data Normalization step).

## Data pipeline
<img src="https://d2908q01vomqb2.cloudfront.net/f1f836cb4ea6efb2a0b1b99f41ad8b103eff4b59/2024/06/03/ML-16611-1.jpg" alt="IDP Architecture" width="auto" height="auto">

## Implementation Guidelines
[See from Prerequisites](https://aws.amazon.com/blogs/machine-learning/scalable-intelligent-document-processing-using-amazon-bedrock/)

----
