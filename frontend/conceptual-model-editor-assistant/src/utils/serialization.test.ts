import { Node, Edge } from "reactflow"
import { DEFAULT_CARDINALITY } from "../definitions/conceptualModel"
import { ConceptualModelJson, JSON_SCHEMA } from "../definitions/conceptualModelJSON"
import { Field } from "../definitions/utility"
import { createTestState } from "../testing/stateSetter"
import { importConceptualModelFromJSON } from "./import"
import {
  convertCardinality,
  convertConceptualModelToJSON,
  convertConceptualModelToObjectSummary,
} from "./serialization"

const createConceptualModelJson = (): ConceptualModelJson => {
  return {
    $schema: JSON_SCHEMA,
    classes: [
      { iri: "student", title: "Student", description: "A person who studies" },
      { iri: "course", title: "Course", description: "" },
      { iri: "person", title: "Person", description: "" },
    ],
    attributes: [
      {
        iri: "name",
        title: "name",
        description: "The name of the student",
        domain: "student",
        domainCardinality: "many",
        range: "",
        rangeCardinality: "one",
      },
    ],
    relationships: [
      {
        iri: "enrolls-in",
        title: "enrolls in",
        description: "",
        domain: "student",
        domainCardinality: "many",
        range: "course",
        rangeCardinality: "many",
      },
    ],
    generalizations: [{ iri: "is-a", title: "is a", description: "", specialClass: "student", generalClass: "person" }],
  }
}

const importConceptualModel = (conceptualModelJson: ConceptualModelJson): { nodes: Node[]; edges: Edge[] } => {
  const nodes = createTestState<Node[]>([])
  const edges = createTestState<Edge[]>([])

  importConceptualModelFromJSON(conceptualModelJson, nodes.set, edges.set)

  return { nodes: nodes.get(), edges: edges.get() }
}

describe("importConceptualModelFromJSON", () => {
  it("creates a node for each class and an edge for each relationship and generalization", () => {
    const { nodes, edges } = importConceptualModel(createConceptualModelJson())

    expect(nodes.map((node) => node.id)).toEqual(["student", "course", "person"])
    expect(nodes[0].data.attributes.map((attribute: { name: string }) => attribute.name)).toEqual(["name"])
    expect(edges.map((edge) => [edge.source, edge.target])).toEqual([
      ["student", "course"],
      ["student", "person"],
    ])
  })

  it("imports a conceptual model that has only classes", () => {
    const conceptualModelJson = {
      $schema: JSON_SCHEMA,
      classes: [{ iri: "student", title: "Student", description: "" }],
    }

    const { nodes, edges } = importConceptualModel(conceptualModelJson as ConceptualModelJson)

    expect(nodes.map((node) => node.id)).toEqual(["student"])
    expect(edges).toEqual([])
  })
})

describe("convertConceptualModelToJSON", () => {
  it("exports an imported conceptual model back to the same JSON", () => {
    const { nodes, edges } = importConceptualModel(createConceptualModelJson())

    expect(convertConceptualModelToJSON(nodes, edges)).toEqual(createConceptualModelJson())
  })
})

describe("convertConceptualModelToObjectSummary", () => {
  it("lists the classes with their attributes and the associations with the class names", () => {
    const { nodes, edges } = importConceptualModel(createConceptualModelJson())

    const summary = convertConceptualModelToObjectSummary(nodes, edges)

    expect(summary.classes.map((clss) => clss[Field.NAME])).toEqual(["Student", "Course", "Person"])
    expect(summary.classes[0].attributes).toEqual([
      { [Field.NAME]: "name", [Field.DESCRIPTION]: "The name of the student", [Field.ORIGINAL_TEXT]: "" },
    ])
    expect(
      summary.associations.map((association) => [
        association[Field.SOURCE_CLASS],
        association[Field.NAME],
        association[Field.TARGET_CLASS],
      ]),
    ).toEqual([
      ["student", "enrolls in", "course"],
      ["student", "is a", "person"],
    ])
  })
})

describe("convertCardinality", () => {
  it.each(["optional-one", "one", "many"])("keeps the known cardinality '%s'", (cardinality) => {
    expect(convertCardinality(cardinality)).toBe(cardinality)
  })

  it.each(["", "one-many", "unknown"])("replaces the unknown cardinality '%s' with the default one", (cardinality) => {
    expect(convertCardinality(cardinality)).toBe(DEFAULT_CARDINALITY)
  })
})
