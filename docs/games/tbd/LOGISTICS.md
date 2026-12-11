# Logistics Network & Construction System

**Status:** Design in progress  
**Scope:** Regional logistics, transport capacity, drones, building construction and commissioning.

## 1. Design philosophy

The logistics system should support an increasingly complex industrial economy without requiring the player to micromanage individual vehicles or deliveries.

The player manages:
- Logistics infrastructure and hub placement.
- Regional network expansion.
- Storage and inventory policies.
- Transport capacity and upgrades.
- Production and construction priorities.

The simulation manages:
- Resource demand and supply matching.
- Delivery reservations.
- Drone dispatching.
- Transport capacity allocation.
- Construction material delivery.
- Building commissioning.

**Core principle:** The player manages logistics infrastructure and policies, not individual deliveries.

---

## 2. Regional logistics networks

### 2.1 Network topology

**Decision: Regional networks.**

A planet contains multiple independent regional logistics networks.

Each regional network:
- Has a geographical coverage area.
- Coordinates resource supply and demand.
- Manages reservations and delivery requests.
- Uses distribution hubs to provide local transport capacity.
- Can exchange resources with other regions through dedicated transfer infrastructure.

Buildings do not automatically share resources across the entire planet.

### 2.2 Network membership

Buildings automatically join an eligible regional network through distribution hub coverage.

There is no need for the player to manually connect individual factories or draw logistics routes.

Multiple distribution hubs can operate within the same regional network.

Proposed connectivity rules:
- A hub establishes a coverage area.
- Overlapping coverage areas connect hubs into one regional network.
- A disconnected hub establishes a separate regional network.
- Dedicated regional transfer stations connect otherwise separate networks.

The network determines which buildings can participate in resource exchange. Physical delivery distance still influences transport capacity.

---

## 3. Distribution hubs

### 3.1 Hub responsibilities

A distribution hub:
- Establishes logistics coverage.
- Coordinates local deliveries.
- Owns a dedicated drone fleet.
- Manages available transport capacity.
- Dispatches drones to fulfil delivery requests.

A distribution hub does not necessarily need to store resources.

### 3.2 Hub sizes and coverage

Coverage is measured in local construction-grid squares from the centre of the hub building.

Illustrative starting values:

| Hub type | Coverage radius |
|---|---:|
| Small hub | 6 squares |
| Large hub | 10 squares |

Coverage is a defined operational limit.

A building must be within an eligible hub's coverage to participate in its regional network.

Because the game uses spherical planets, coverage is measured using the local construction grid rather than global latitude/longitude coordinates.

The exact building-footprint eligibility rule remains to be finalized.

### 3.3 Coverage upgrades

**Decision: Fixed base coverage with technology-based expansion.**

Each hub has a base coverage radius. Research can increase that radius through upgrades.

Coverage and transport capacity are independent properties.

A hub can have:
- Large coverage but insufficient transport capacity.
- Small coverage but substantial transport capacity.
- Large coverage and substantial transport capacity.

### 3.4 Dedicated drone fleets

**Decision: Each distribution hub owns its own dedicated fleet.**

A hub cannot borrow unused drones from another hub.

Consequences:
- Every hub has independent transport capacity.
- Adding a hub increases regional transport capacity.
- Hub placement affects delivery distances.
- Fleet capacity becomes a meaningful infrastructure investment.

How drones are initially delivered to hubs and how fleets are replenished remains to be designed.

---

## 4. Hub storage model

**Decision: Hybrid storage.**

Distribution coordination and physical resource storage are separate responsibilities.

### Distribution hub
- Coordinates transport.
- Manages its drone fleet.
- Matches supply and demand.
- Does not require large resource storage.

A small operational buffer could be considered later.

### Warehouse
- Holds physical inventory.
- Offers resources to the logistics network.
- Accepts incoming deliveries.
- Has finite storage capacity.
- Supports inventory policies such as minimum, desired and maximum stock.

### Direct delivery

Factories can deliver resources directly to other factories.

Examples:
- Mine → Smelter.
- Smelter → Component factory.
- Smelter → Warehouse.
- Warehouse → Component factory.

Resources do not need to pass through a warehouse.

Warehouses provide buffering, stockpiling and regional resource distribution.

---

## 5. Resource delivery model

The logistics system uses three fundamental concepts.

### Supply
A resource quantity available at a factory or warehouse.

### Demand
A request for resources from a destination factory or storage facility.

### Reservation
A reservation prevents the same resources from being allocated to multiple deliveries.

### Delivery lifecycle

1. Demand created.
2. Eligible supply identified.
3. Resources reserved.
4. Transport dispatched.
5. Resources collected.
6. Resources delivered.
7. Reservation completed and inventory reconciled.

Inventory accounting must consider:
- Current inventory.
- Reserved resources.
- Incoming deliveries.

This prevents duplicate requests while shipments are already in progress.

### Factory behaviour

Factories use a demand-driven supply model.

- Input inventory falls below its minimum.
- A replenishment request is created to reach the desired inventory level.
- Existing reservations and incoming deliveries are considered.
- Production runs when inputs, power and output capacity are available.
- Surplus output is stored.
- Production pauses when output storage is full.

Factories do not need to know where their resources originate or which vehicles transport them.

---

## 6. Transport capacity and throughput

### 6.1 Simulation philosophy

**Proposed approach: Calculate throughput per hub instead of simulating every drone individually.**

The simulation should model transport work and capacity, not the physical movement of every vehicle.

Drones can still be visually represented in the game. Their visual movement is separate from the economic simulation.

### 6.2 Drone properties

Each hub has a fleet with properties such as:

| Property | Meaning |
|---|---|
| Fleet size | Number of drones |
| Cargo capacity | Maximum quantity carried per trip |
| Travel speed | Movement speed |
| Handling time | Loading and unloading time |

### 6.3 Delivery workload

A delivery consumes transport capacity based on its quantity and effective travel distance.

Illustrative example:

- Delivery quantity: 100 iron ingots.
- Drone cargo capacity: 10 ingots.
- Round-trip distance: 12 squares.
- Drone speed: 2 squares per minute.
- Loading and unloading: 1 minute.

Number of trips:

`100 / 10 = 10 trips`

Trip duration:

`12 / 2 + 1 = 7 minutes`

Total transport workload:

`10 × 7 = 70 drone-minutes`

### 6.4 Theoretical throughput

A simplified throughput estimate:

`Throughput = (Fleet size × Cargo capacity) / Average trip cycle time`

For example, a hub with 12 drones, 10 units of cargo capacity per drone and a 7-minute trip cycle has a theoretical capacity of:

`(12 × 10) / 7 = 17.14 units per minute`

This is an illustrative continuous-delivery estimate, not a final simulation formula.

### 6.5 Distance and throughput

Shorter deliveries consume less transport capacity than longer deliveries.

Consequently:
- Compact industrial clusters are more efficient.
- Dispersed factories consume more logistics capacity.
- Hub placement matters.
- Drone speed and cargo upgrades improve efficiency.
- Additional hubs can improve regional throughput.

### 6.6 Overload and backlog

Demand can exceed available transport capacity.

The system should distinguish:
- Total demand.
- Available transport capacity.
- Fulfilled deliveries.
- Backlog of outstanding deliveries.

When overloaded, deliveries wait for available capacity.

Factories eventually experience input shortages and reduce or stop production.

The system should expose this as a diagnosable logistics bottleneck rather than causing catastrophic failure.

### 6.7 Simulation simplification

The simulation can allocate transport work across outstanding requests in discrete intervals.

Average delivery distance can be used for hub-level throughput estimates and dashboards.

Individual delivery accounting can still use the specific delivery's distance and cargo quantity.

Physical drone positions do not need to be simulated for economic correctness.

---

## 7. Inter-regional logistics

Separate regional networks require dedicated infrastructure to exchange resources.

### Regional Transfer Station

**Proposed building type.**

Responsibilities:
- Connect separate regional networks.
- Receive export deliveries.
- Hold temporary transfer inventory.
- Dispatch resources to another region.
- Provide limited transport capacity and throughput.

It is distinct from a regular warehouse, although it may have a small buffer.

Dedicated warehouses can provide larger storage capacity.

### Gameplay consequences

Regional transport creates additional economic constraints.

Example:

- Region A produces 500 iron ingots per minute.
- Region B consumes 400 iron ingots per minute.
- The transfer connection can move only 250 ingots per minute.

Region B cannot sustain its intended production despite sufficient planetary production.

Potential solutions:
- Upgrade the transfer station.
- Add another transfer connection.
- Increase vehicle capacity.
- Increase transport speed.
- Produce more resources locally.

Local drones and inter-regional transport should be separate logistics tiers.

The exact vehicle type and mechanics for inter-regional transport remain open.

---

## 8. Building construction

### 8.1 Construction cost

**Proposed foundational mechanic: Every building has a construction recipe.**

A construction definition can include:

| Attribute | Purpose |
|---|---|
| Construction recipe | Required building materials |
| Construction duration | Time required to construct |
| Operational equipment | Machinery or drones required |
| Energy requirement | Power required for operation |
| Footprint | Space occupied on the grid |
| Maintenance | Potential later-game requirement |

Illustrative small logistics hub:

| Material | Quantity |
|---|---:|
| Iron plates | 40 |
| Circuits | 12 |
| Copper wire | 20 |
| Construction time | 2 minutes |

Values are examples only.

### 8.2 Construction lifecycle

1. Player places a blueprint.
2. Construction system requests required materials.
3. Construction drones collect and deliver materials.
4. Building is constructed.
5. Operational equipment is delivered.
6. Building becomes operational.

Construction and commissioning are separate lifecycle stages.

A building can be fully constructed but not yet operational because its equipment has not arrived.

### 8.3 Material delivery

**Proposed approach: Gradual material delivery.**

Materials are delivered as construction progresses rather than requiring the full recipe to be available upfront.

Benefits:
- Construction becomes part of the logistics simulation.
- Large projects compete for transport capacity.
- The player can queue blueprints without having every resource immediately available.
- Construction can progress as the industrial economy produces more materials.

---

## 9. Building commissioning and operational equipment

A building requires more than its physical construction materials.

It can also require operational equipment.

Examples:
- Logistics hub: logistics drones.
- Mining facility: extraction equipment.
- Power plant: machinery and potentially fuel.
- Research laboratory: laboratory equipment.

### Logistics hub commissioning

Illustrative small hub:

| Requirement | Quantity |
|---|---:|
| Construction materials | Defined by recipe |
| Initial logistics drones | 12 |
| Operational status | After commissioning |

The initial drone fleet is a separate commissioning requirement.

This distinction allows advanced buildings to require increasingly sophisticated equipment as technology progresses.

---

## 10. Drone types

Two distinct drone categories are proposed.

### Construction drones
- Transport construction materials.
- Support building construction.
- Expand infrastructure.

### Logistics drones
- Transport resources between buildings.
- Fulfil factory and warehouse requests.
- Provide regional logistics capacity.

They are separate products with separate manufacturing costs and technological progression.

### Drone carriers

**Concept introduced: Autonomous drone carriers.**

Drone carriers transport logistics drones to hubs.

The player should not need to:
- Pilot carriers.
- Load individual drones manually.
- Fly to individual hubs.
- Drop drones at specific locations.
- Repeat this process for every fleet replenishment.

Instead, carriers should operate as part of the logistics economy.

Potential delivery lifecycle:

1. Hub requests additional drones.
2. Drone factory manufactures them.
3. Logistics system identifies the delivery requirement.
4. Available carrier transports a batch.
5. Hub receives the drones.

The carrier could eventually be a visible vehicle and a dedicated technology.

Initially, delivery could be abstracted to avoid introducing unnecessary early-game complexity.

**The visual carrier is optional; the logistical delivery is essential.**

---

## 11. Gameplay consequences

The logistics design creates several strategic dimensions.

| System | Player decision | Gameplay challenge |
|---|---|---|
| Hub coverage | Where to place hubs | Buildings outside coverage |
| Hub capacity | Fleet size and upgrades | Transport congestion |
| Factory placement | Where to build production | Delivery distances |
| Warehousing | Where to store resources | Storage limitations |
| Regional transfers | How to connect regions | Inter-regional bottlenecks |
| Construction | Which blueprints to queue | Material availability and transport capacity |
| Commissioning | Which equipment to manufacture | Operational readiness |

### Industrial clustering

Factories benefit from being located close to their suppliers and consumers.

### Regional specialization

Regions can specialize in different production stages.

For example:
- Region A: mining and refining.
- Region B: component manufacturing.
- Region C: advanced manufacturing.

### Infrastructure investment

Additional hubs, warehouses and transfer stations unlock industrial capacity without requiring the player to manually manage delivery routes.

### Bottleneck diagnosis

The player should be able to identify whether a production problem is caused by:
- Insufficient resource production.
- Insufficient hub capacity.
- Excessive delivery distances.
- An overloaded transfer station.
- Missing storage capacity.
- Missing operational equipment.

---

## 12. Technology progression

The logistics system can develop alongside the industrial eras.

| Era | Logistics capabilities |
|---|---|
| Planetary establishment | Basic local hubs and small drones |
| Industrialization | Larger hubs, greater coverage, improved drone capacity |
| Orbital industry | Dedicated regional transfer infrastructure |
| Interplanetary civilization | Planetary stations and cargo vessels |
| Stellar engineering | Advanced autonomous logistics infrastructure |

Technology can improve:
- Hub coverage.
- Drone cargo capacity.
- Drone speed.
- Fleet size.
- Transfer capacity.
- Carrier capacity.
- Construction automation.

---

## 13. Confirmed design decisions

| Decision | Status |
|---|---|
| Regional network topology | Confirmed |
| Hybrid hub/storage model | Confirmed |
| Direct factory-to-factory delivery | Supported |
| Dedicated drone fleet per hub | Confirmed |
| Fixed base hub coverage | Confirmed |
| Technology-based coverage expansion | Confirmed |
| Separate coverage and throughput | Confirmed |
| Small hub coverage: 6 squares | Illustrative starting value |
| Large hub coverage: 10 squares | Illustrative starting value |
| Construction recipes for buildings | Proposed |
| Separate commissioning requirements | Proposed |
| Gradual construction material delivery | Preferred proposal |
| Separate construction and logistics drones | Proposed |
| Autonomous drone carriers | Future concept |
| Per-hub abstract throughput calculation | Preferred simulation approach |

---

## 14. Open design questions

These topics remain unresolved and should be explored in future design discussions.

1. **Hub coverage eligibility:** Must an entire building footprint fit inside coverage, or is its centre sufficient?
2. **Overlapping hubs:** How should buildings be assigned when multiple hubs cover them?
3. **Hub throughput allocation:** How should competing delivery requests share available drone capacity?
4. **Drone replenishment:** How are additional drones delivered to an existing hub?
5. **Drone carriers:** What are their capacities, availability and progression requirements?
6. **Regional transfer transport:** What vehicle and infrastructure types connect separate regions?
7. **Construction drones:** Are they a global construction fleet, hub-based fleet or separate construction infrastructure?
8. **Construction priority:** How should multiple queued blueprints compete for construction capacity?
9. **Building dismantling:** What proportion of construction materials and operational equipment can be recovered?

---

## 15. Guiding design principle

The logistics system should create meaningful industrial planning challenges without requiring tedious vehicle management.

The player builds infrastructure, configures production and expands capacity.

The simulation handles the detailed operational work.

The goal is an increasingly autonomous industrial civilization in which logistics becomes more sophisticated as the player's economy grows.

---

## 16. Review feedback (2026-12-11)

Review by Claude, written in Simplified Technical English. The items are in order of importance. Items 1 to 4 change the central simulation model. Fix them before you build anything. Items 5 to 10 are details that you can fix while you build the prototype.

### 16.1 Delivery between hubs is not defined (important)

Section 2.2 says that hubs with overlapping coverage make one network. Section 3.4 says that each hub has its own fleet and cannot borrow drones.

The document does not say which fleet does a delivery when the source is in the area of Hub 1 and the destination is in the area of Hub 2.

Possible rules:
- The hub nearest to the source does the delivery.
- The hub nearest to the destination does the delivery.
- The two hubs share the cost.

You must select one rule. Without it, a "dedicated fleet" has no clear meaning inside a network with more than one hub.

### 16.2 The distance model does not match the claim about hub placement

Section 6.3 uses one "round-trip distance". A real drone trip has three parts:
1. Hub to source.
2. Source to destination.
3. Destination back to the hub.

Section 3.4 says that "hub placement affects delivery distances". This is only true if the formula includes the legs to and from the hub. Write the distance formula explicitly.

### 16.3 The early game cannot start (bootstrap problem)

A hub needs materials and 12 drones before it operates (section 9). Construction drones deliver materials (section 8.2). Drones come from a factory, and the factory needs construction too.

The document does not say how the first hub, the first drones and the first factory come to exist. Add a section for the starting state. For example: a landing ship with a pre-built hub and a starting fleet.

### 16.4 Construction transport contradicts itself

- Section 8.2 says that construction drones deliver materials.
- Section 8.3 says that large projects "compete for transport capacity". This implies logistics drones.
- Open question 7 asks again who owns construction drones.

Select one model and remove the other text.

### 16.5 Supply selection rules are missing

Section 5 says that the system finds "eligible supply". It does not say how it selects one source when there are many. Define the order, for example: nearest first, factory before warehouse.

There is also a loop risk. Two warehouses with minimum stock rules can send the same resource back and forth. Add a rule to stop this. For example: a warehouse never supplies another warehouse with the same policy.

### 16.6 Reservations need a failure path

The delivery lifecycle has only a success path. Add what happens when:
- The player removes the source building after reservation.
- The destination becomes full.
- A delivery waits in the backlog for a very long time.

### 16.7 A "unit" of cargo is not defined

Cargo capacity is "10 ingots", and throughput is "units per minute". A drone can probably carry more circuits than steel beams. Define one cargo unit (mass, volume or stack size). Also state that partial loads round up. For example, 95 items with capacity 10 needs 10 trips, not 9.5.

### 16.8 The reason for regional networks is weak

The player can probably place hubs close together and make one big network. If that is free, the transfer-station constraint (section 7) never applies. Give a reason for networks to split, such as:
- Terrain (oceans, mountains).
- A maximum network size.
- Hub cost or upkeep.

### 16.9 Spherical grid edge cases

Section 3.2 measures coverage on the "local construction grid". A grid cannot cover a sphere without seams or distortion. State how coverage works across a seam between two grid areas.

### 16.10 Status words are not consistent

The decision table (section 13) uses seven status words: Confirmed, Supported, Proposed, Preferred proposal, Future concept, Illustrative starting value, and Preferred simulation approach. The heading says "Confirmed design decisions", but half of the rows are not confirmed.

Use a fixed set of three words, for example: **Confirmed / Proposed / Open**. Also make the section text agree with the table. Section 6.1 says "Proposed", but the table says "Preferred".

### 16.11 Smaller points

- **Simulation interval:** Section 6.7 uses "discrete intervals" but does not give a length. Give a start value, for example one second.
- **Overload priority:** Section 6.6 does not say which delivery goes first when capacity is low. Open question 3 covers this, but construction and production must also share the same capacity. Say who wins.
- **Drone loss:** If drones never break or wear out, replenishment is only for upgrades. State whether drones can be lost.
- **Diagnosis UI:** Section 11 lists six causes the player must see. No section says how the game shows them. Add a short note about the UI, such as a hub panel or a network overlay.
- **Maintenance:** It appears only in one table row. Remove it, or add it to the open questions.
- **File location:** Done. This file is now `docs/games/tbd/LOGISTICS.md`, next to `DESIGN.md`.