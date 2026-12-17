"""Explicit provenance of a checked pre-emission presentation transfer."""
from typing import NamedTuple


class PreEmissionTransfer(NamedTuple):
    """An accepted omission branch and its retained target at this stage.

    Source indices include previously hidden members accepted by the same
    branch. This record is not an emission owner or a new proof premise.
    """
    reason: str
    source_indices: tuple[int, ...]
    target_index: int
    already_hidden_indices: tuple[int, ...]


class PreEmissionTransferStage(NamedTuple):
    """Accepted records and the actual hidden/protected state at pass entry."""
    transfers: tuple[PreEmissionTransfer, ...]
    already_hidden_indices: frozenset[int]
    protected_indices: frozenset[int]


def resolve_pre_emission_transfers(parents, order, stages, final_hidden):
    """Resolve checked records to forward paths, not to emission ownership.

    parents contains identity-based premise indices for one proof model.
    stages are supplied in actual execution order. Unrelated omissions may
    grow between stages. Reject ambiguous, inconsistent or dangling paths
    atomically with ValueError; never infer an edge from a rendered sentence.
    """
    count = len(parents)

    def valid_index(index):
        return type(index) is int and 0 <= index < count

    def indices(values):
        values = tuple(values)
        if any(not valid_index(i) for i in values) or len(set(values)) != len(values):
            raise ValueError('invalid or duplicate step index')
        return set(values)

    order = tuple(order)
    displayed = indices(order)
    positions = {i: p for p, i in enumerate(order)}
    final_hidden = indices(final_hidden)
    parents = tuple(tuple(ps) for ps in parents)
    consumers = [set() for _ in parents]
    dependencies = []
    for i, ps in enumerate(parents):
        if any(not valid_index(p) for p in ps):
            raise ValueError('invalid premise index')
        dependencies.append(len(set(ps)))
        for p in ps:
            consumers[p].add(i)
    ready = [i for i, degree in enumerate(dependencies) if degree == 0]
    visited = 0
    while ready:
        i = ready.pop()
        visited += 1
        for child in consumers[i]:
            dependencies[child] -= 1
            if dependencies[child] == 0:
                ready.append(child)
    if visited != count:
        raise ValueError('cyclic proof graph')

    edges = {}
    previous_hidden = set()
    for stage in stages:
        if type(stage) is not PreEmissionTransferStage or type(stage.transfers) is not tuple:
            raise ValueError('invalid transfer stage')
        hidden = indices(stage.already_hidden_indices)
        protected = indices(stage.protected_indices)
        if not previous_hidden <= hidden:
            raise ValueError('prior hidden state decreased')
        stage_edges = {}
        targets = set()
        for record in stage.transfers:
            if (type(record) is not PreEmissionTransfer or type(record.reason) is not str
                    or not record.reason.strip() or type(record.source_indices) is not tuple
                    or type(record.already_hidden_indices) is not tuple):
                raise ValueError('invalid transfer record')
            members = indices(record.source_indices)
            prior = indices(record.already_hidden_indices)
            target = record.target_index
            if (not members or not valid_index(target) or target not in displayed
                    or target in members or target in hidden or target in protected
                    or not members <= displayed or members & protected):
                raise ValueError('invalid or protected transfer branch')
            if prior != members & hidden:
                raise ValueError('prior hidden members disagree with pass entry')
            if any(positions[i] >= positions[target] for i in members):
                raise ValueError('nonforward transfer')
            if members.intersection(edges) or members.intersection(stage_edges) or target in targets:
                raise ValueError('competing transfer records')
            # Every member must be an actual ancestor of the retained target.
            ancestors, pending = set(), list(parents[target])
            while pending:
                i = pending.pop()
                if i not in ancestors:
                    ancestors.add(i)
                    pending.extend(parents[i])
            if not members <= ancestors:
                raise ValueError('transfer source is not an ancestor')
            if any(consumers[i] - members - {target} for i in members):
                raise ValueError('transfer source has an outside consumer')
            stage_edges.update((i, target) for i in members)
            targets.add(target)
        if targets.intersection(stage_edges):
            raise ValueError('same-stage transfer chain')
        edges.update(stage_edges)
        previous_hidden = hidden | set(stage_edges)
    if not previous_hidden <= final_hidden:
        raise ValueError('final hidden state lost an accepted omission')

    paths = {}
    for source in sorted(edges):
        path = [source]
        while path[-1] in edges:
            target = edges[path[-1]]
            if target in path:
                raise ValueError('cyclic transfer')
            path.append(target)
        if path[-1] in final_hidden:
            raise ValueError('terminal transfer target is hidden')
        paths[source] = tuple(path)
    return paths


def bind_pre_emission_transfer_owners(lines, owners, parents, order, stages, final_hidden):
    """Return checked merged owners for the actual retained body rows.

    Resolve the recorded lifecycle, then bind only an existing direct owner
    by step index. Never discover an owner by searching for matching text.
    Reject the entire connection if any source or target conflicts; leave
    the supplied rows and owner mapping unchanged in every case.
    """
    from phase178_r17r3_common_renderer.projection import (
        MergedEmissionOwner, group_emission_owners,
    )

    paths = resolve_pre_emission_transfers(parents, order, stages, final_hidden)
    group_emission_owners(owners, lines)
    result = dict(owners)
    if not paths:
        return result
    if lines.count('証明') != 1 or lines.count('□') != 1:
        raise ValueError('invalid proof body boundaries')
    begin, end = lines.index('証明'), lines.index('□')
    if begin >= end:
        raise ValueError('invalid proof body boundaries')
    if set(paths).intersection(owners):
        raise ValueError('transfer source already has an emission owner')
    by_target = {}
    for source, path in paths.items():
        by_target.setdefault(path[-1], []).append(source)
    for target, sources in sorted(by_target.items()):
        entry = owners.get(target)
        if type(entry) is not tuple or len(entry) != 2:
            raise ValueError('terminal transfer target lacks a direct owner')
        position, text = entry
        if not begin < position < end:
            raise ValueError('terminal owner is outside proof body')
        members = tuple(sorted((*sources, target)))
        merged = MergedEmissionOwner(position, text, members)
        result.update((index, merged) for index in members)
    group_emission_owners(result, lines)
    return result
