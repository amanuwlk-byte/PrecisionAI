
import json
from collections import Counter, deque

import numpy as np
import onnx
import onnxruntime as ort

MODEL_PATH = r"C:\Users\amanu\PrecisionAI\models\PHIAI_100K.onnx"


def build_graph_maps(model):
    graph = model.graph
    initializer_names = {item.name for item in graph.initializer}
    producers = {}
    consumers = {}

    for index, node in enumerate(graph.node):
        for output_name in node.output:
            producers[output_name] = (index, node)
        for input_name in node.input:
            if input_name not in initializer_names:
                consumers.setdefault(input_name, []).append((index, node))

    return graph, initializer_names, producers, consumers


def trace_input(graph_input, consumers, max_edges=500):
    queue = deque([(graph_input, 0)])
    visited_edges = set()
    records = []

    while queue:
        tensor_name, depth = queue.popleft()

        for index, node in consumers.get(tensor_name, []):
            edge = (tensor_name, index)

            if edge in visited_edges:
                continue

            visited_edges.add(edge)
            records.append((depth, tensor_name, index, node))

            if node.op_type != "Conv":
                for output_name in node.output:
                    queue.append((output_name, depth + 1))

    if len(records) > max_edges:
        print("WARNING: Input trace exceeded the display limit.")

    return records


def trace_output(output_tensor, producers, initializers, max_depth=40):
    queue = deque([(output_tensor, 0)])
    visited = set()
    records = []

    while queue:
        tensor_name, depth = queue.popleft()

        if depth > max_depth:
            continue

        if tensor_name not in producers:
            continue

        index, node = producers[tensor_name]
        edge = (index, tensor_name)

        if edge in visited:
            continue

        visited.add(edge)
        records.append((depth, index, node, tensor_name))

        for input_name in node.input:
            if input_name in producers and input_name not in initializers:
                queue.append((input_name, depth + 1))

    return records


def inspect_model(model_path):
    print("=" * 68)
    print("PRECISION AI - STAGE A MODEL AUDIT")
    print("=" * 68)

    model = onnx.load(model_path)
    onnx.checker.check_model(model)

    print("\n[1] MODEL INFORMATION")
    print("IR version:", model.ir_version)
    print("Producer:", model.producer_name, model.producer_version)
    print("Opsets:", [(op.domain, op.version) for op in model.opset_import])

    print("\n[2] MODEL METADATA")
    if model.metadata_props:
        for item in model.metadata_props:
            print(f"{item.key}: {item.value}")
    else:
        print("No custom metadata found.")

    graph, initializers, producers, consumers = build_graph_maps(model)
    counts = Counter(node.op_type for node in graph.node)

    print("\n[3] GRAPH INVENTORY")
    print("Nodes:", len(graph.node))
    print("Initializers:", len(initializers))
    print("Operators:", dict(counts.most_common(20)))
    print("NonMaxSuppression present:", counts.get("NonMaxSuppression", 0) > 0)

    print("\n[4] INPUT GRAPH TRACE")
    for graph_input in graph.input:
        if graph_input.name in initializers:
            continue

        dimensions = [
            dim.dim_value if dim.dim_value > 0 else dim.dim_param
            for dim in graph_input.type.tensor_type.shape.dim
        ]

        print(f"\nInput: {graph_input.name}")
        print("Shape:", dimensions)
        print("Element type:", graph_input.type.tensor_type.elem_type)

        for depth, source, index, node in trace_input(
            graph_input.name, consumers
        ):
            print(
                "  " * (depth + 1),
                f"{source} -> [{index}] {node.op_type} "
                f"-> {list(node.output)}"
            )

    print("\n[5] OUTPUT GRAPH TRACE")
    for graph_output in graph.output:
        dimensions = [
            dim.dim_value if dim.dim_value > 0 else dim.dim_param
            for dim in graph_output.type.tensor_type.shape.dim
        ]

        print(f"\nOutput: {graph_output.name}")
        print("Shape:", dimensions)

        for depth, index, node, output_name in trace_output(
            graph_output.name, producers, initializers
        ):
            print(
                "  " * (depth + 1),
                f"[{index}] {node.op_type} produces {output_name}"
            )
            print("  " * (depth + 2), "Inputs:", list(node.input))

    print("\n[6] ONNX RUNTIME AND DIRECTML TEST")

    options = ort.SessionOptions()
    options.enable_profiling = True
    options.profile_file_prefix = "phiai_stage_a_profile"

    session = ort.InferenceSession(
        model_path,
        sess_options=options,
        providers=["DmlExecutionProvider", "CPUExecutionProvider"],
    )

    print("Active providers:", session.get_providers())

    input_meta = session.get_inputs()[0]
    output_meta = session.get_outputs()[0]

    input_shape = [
        dimension if isinstance(dimension, int) and dimension > 0 else 1
        for dimension in input_meta.shape
    ]

    random_generator = np.random.default_rng(seed=42)
    test_input = random_generator.uniform(
        0.0, 1.0, size=input_shape
    ).astype(np.float32)

    output = session.run(
        [output_meta.name],
        {input_meta.name: test_input}
    )[0]

    profile_path = session.end_profiling()

    print("Input:", input_meta.name, input_shape, input_meta.type)
    print("Output:", output_meta.name, output.shape, output.dtype)

    if output.shape != (1, 5, 2100):
        raise ValueError(
            f"Unexpected output shape: {output.shape}. "
            "Expected (1, 5, 2100)."
        )

    predictions = output[0]

    print("\nOutput channel statistics:")
    for channel in range(5):
        values = predictions[channel]
        print(
            f"Channel {channel}: "
            f"min={values.min():.6f}, "
            f"max={values.max():.6f}, "
            f"mean={values.mean():.6f}, "
            f"std={values.std():.6f}"
        )

    with open(profile_path, "r", encoding="utf-8") as file:
        events = json.load(file)

    provider_counts = Counter(
        event.get("args", {}).get("provider", "Unknown")
        for event in events
        if event.get("cat") == "Node"
    )

    print("\nExecution provider counts:", dict(provider_counts))
    print("Profile saved:", profile_path)

    print("\nSTAGE A AUDIT FINISHED.")


if __name__ == "__main__":
    inspect_model(MODEL_PATH)
