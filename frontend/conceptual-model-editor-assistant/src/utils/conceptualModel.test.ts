import { Node, Edge } from "reactflow"
import { Association, Attribute, BLANK_CLASS, Class, NodeData, blankAttribute } from "../definitions/conceptualModel"
import { Field, ItemType } from "../definitions/utility"
import { createTestState } from "../testing/stateSetter"
import { createEdgeUniqueID, createIRIFromName, createNameFromIRI, onAddItem, onRemove } from "./conceptualModel"

const createClass = (name: string): Class => {
  return { ...BLANK_CLASS, [Field.IRI]: createIRIFromName(name), [Field.NAME]: name }
}

const createAttribute = (name: string, sourceClassIRI: string): Attribute => {
  return {
    ...blankAttribute,
    [Field.IRI]: createIRIFromName(name),
    [Field.NAME]: name,
    [Field.SOURCE_CLASS]: sourceClassIRI,
  }
}

const createAssociation = (name: string, sourceClassIRI: string, targetClassIRI: string): Association => {
  return {
    [Field.IRI]: createIRIFromName(name),
    [Field.NAME]: name,
    [Field.TYPE]: ItemType.ASSOCIATION,
    [Field.DESCRIPTION]: "",
    [Field.ORIGINAL_TEXT]: "",
    [Field.ORIGINAL_TEXT_INDEXES]: [],
    [Field.SOURCE_CLASS]: sourceClassIRI,
    [Field.TARGET_CLASS]: targetClassIRI,
    [Field.SOURCE_CARDINALITY]: "",
    [Field.TARGET_CARDINALITY]: "",
  }
}

const getAttributeNames = (node: Node): string[] => {
  const nodeData: NodeData = node.data
  return nodeData.attributes.map((attribute) => attribute[Field.NAME])
}

describe("createIRIFromName", () => {
  it.each([
    ["Student", "student"],
    ["Road Vehicle", "road-vehicle"],
    ["road   vehicle  type", "road-vehicle-type"],
  ])("converts the name '%s' to the IRI '%s'", (name, expectedIRI) => {
    expect(createIRIFromName(name)).toBe(expectedIRI)
  })

  it("is reversed by createNameFromIRI for a lower case name", () => {
    expect(createNameFromIRI(createIRIFromName("road vehicle"))).toBe("road vehicle")
  })
})

describe("onAddItem", () => {
  it("adds a class as a new node", () => {
    const nodes = createTestState<Node[]>([])
    const edges = createTestState<Edge[]>([])

    const isAdded = onAddItem(createClass("Road Vehicle"), nodes.set, edges.set)

    expect(isAdded).toBe(true)
    expect(nodes.get().map((node) => node.id)).toEqual(["road-vehicle"])
    expect(nodes.get()[0].data.class[Field.NAME]).toBe("Road Vehicle")
  })

  it("does not add a class whose node already exists", () => {
    const nodes = createTestState<Node[]>([])
    const edges = createTestState<Edge[]>([])
    onAddItem(createClass("student"), nodes.set, edges.set)

    const isAdded = onAddItem(createClass("student"), nodes.set, edges.set)

    expect(isAdded).toBe(false)
    expect(nodes.get()).toHaveLength(1)
  })

  it("adds an attribute to the node of its source class", () => {
    const nodes = createTestState<Node[]>([])
    const edges = createTestState<Edge[]>([])
    onAddItem(createClass("student"), nodes.set, edges.set)
    onAddItem(createClass("course"), nodes.set, edges.set)

    const isAdded = onAddItem(createAttribute("name", "student"), nodes.set, edges.set)

    expect(isAdded).toBe(true)
    expect(getAttributeNames(nodes.get()[0])).toEqual(["name"])
    expect(getAttributeNames(nodes.get()[1])).toEqual([])
  })

  it("does not add an attribute the node already has", () => {
    const nodes = createTestState<Node[]>([])
    const edges = createTestState<Edge[]>([])
    onAddItem(createClass("student"), nodes.set, edges.set)
    onAddItem(createAttribute("name", "student"), nodes.set, edges.set)

    const isAdded = onAddItem(createAttribute("name", "student"), nodes.set, edges.set)

    expect(isAdded).toBe(false)
    expect(getAttributeNames(nodes.get()[0])).toEqual(["name"])
  })

  it("adds an association as an edge and creates the missing nodes", () => {
    const nodes = createTestState<Node[]>([])
    const edges = createTestState<Edge[]>([])
    onAddItem(createClass("student"), nodes.set, edges.set)

    const isAdded = onAddItem(createAssociation("enrolls in", "student", "course"), nodes.set, edges.set)

    expect(isAdded).toBe(true)
    expect(nodes.get().map((node) => node.id)).toEqual(["student", "course"])
    expect(edges.get()).toHaveLength(1)
    expect(edges.get()[0]).toMatchObject({
      id: createEdgeUniqueID("student", "course", "enrolls-in"),
      source: "student",
      target: "course",
    })
  })

  it("does not add the same association between the same nodes twice", () => {
    const nodes = createTestState<Node[]>([])
    const edges = createTestState<Edge[]>([])
    onAddItem(createAssociation("enrolls in", "student", "course"), nodes.set, edges.set)

    const isAdded = onAddItem(createAssociation("enrolls in", "student", "course"), nodes.set, edges.set)

    expect(isAdded).toBe(false)
    expect(edges.get()).toHaveLength(1)
  })
})

describe("onRemove", () => {
  it("removes the node of a class", () => {
    const nodes = createTestState<Node[]>([])
    const edges = createTestState<Edge[]>([])
    onAddItem(createClass("student"), nodes.set, edges.set)
    onAddItem(createClass("course"), nodes.set, edges.set)

    onRemove(createClass("student"), nodes.set, edges.set)

    expect(nodes.get().map((node) => node.id)).toEqual(["course"])
  })

  it("removes an attribute from its node", () => {
    const nodes = createTestState<Node[]>([])
    const edges = createTestState<Edge[]>([])
    onAddItem(createClass("student"), nodes.set, edges.set)
    onAddItem(createAttribute("name", "student"), nodes.set, edges.set)
    onAddItem(createAttribute("age", "student"), nodes.set, edges.set)

    onRemove(createAttribute("name", "student"), nodes.set, edges.set)

    expect(getAttributeNames(nodes.get()[0])).toEqual(["age"])
  })

  it("removes the edge of an association", () => {
    const nodes = createTestState<Node[]>([])
    const edges = createTestState<Edge[]>([])
    const association = createAssociation("enrolls in", "student", "course")
    onAddItem(association, nodes.set, edges.set)

    onRemove(association, nodes.set, edges.set)

    expect(edges.get()).toEqual([])
  })
})
