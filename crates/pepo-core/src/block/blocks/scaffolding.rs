use pepo_data::block_properties::ScaffoldingLikeProperties;
use pepo_data::fluid::Fluid;
use pepo_data::{Block, BlockDirection, BlockStateId};
use pepo_macros::pepo_block;
use pepo_util::math::position::BlockPos;
use pepo_world::tick::TickPriority;
use pepo_world::world::{BlockAccessor, BlockFlags};

use crate::block::{
    BlockBehaviour, CanPlaceAtArgs, GetStateForNeighborUpdateArgs, OnPlaceArgs,
    OnScheduledTickArgs, PlacedArgs,
};
use crate::entity::EntityBase;
use crate::entity::falling::FallingEntity;
use pepo_util::math::boundingbox::BoundingBox;
use pepo_util::math::vector3::Vector3;

#[pepo_block("minecraft:scaffolding")]
pub struct ScaffoldingBlock;

/// Vanilla `ScaffoldingBlock.getCollisionShape` for an entity, in block coordinates: solid on top (and its four legs)
/// only for an entity above it that is not sneaking down.
pub(crate) fn collision_shapes_for_entity(
    entity: &dyn EntityBase,
    position: &BlockPos,
    state_id: BlockStateId,
) -> Vec<BoundingBox> {
    let entity = entity.get_entity();
    // vanilla `EntityCollisionContext.isAbove`, with the top of the shape relative to the block
    let above =
        |top: f64| entity.pos.load().y > f64::from(position.0.y) + top - f64::from(1.0E-5f32);
    let cuboid = |min: [f64; 3], max: [f64; 3]| {
        BoundingBox::new(
            Vector3::new(min[0], min[1], min[2]),
            Vector3::new(max[0], max[1], max[2]),
        )
    };
    if above(1.0) && !entity.is_sneaking() {
        let mut shapes = vec![cuboid([0.0, 0.875, 0.0], [1.0, 1.0, 1.0])];
        for (x, z) in [(0.0, 0.0), (0.875, 0.0), (0.0, 0.875), (0.875, 0.875)] {
            shapes.push(cuboid([x, 0.0, z], [x + 0.125, 1.0, z + 0.125]));
        }
        return shapes;
    }
    let properties = ScaffoldingLikeProperties::from_state_id(state_id);
    if properties.distance != 0 && properties.bottom && above(0.0) {
        return vec![cuboid([0.0, 0.0, 0.0], [1.0, 0.125, 1.0])];
    }
    Vec::new()
}

impl ScaffoldingBlock {
    #[must_use]
    pub fn get_distance(world: &dyn BlockAccessor, pos: &BlockPos) -> u8 {
        let below_pos = pos.down();
        let (below_block, below_state) = world.get_block_and_state(&below_pos);
        if below_block == &Block::SCAFFOLDING {
            return ScaffoldingLikeProperties::from_state_id(below_state.id).distance;
        } else if below_state.is_side_solid(BlockDirection::Up) {
            return 0;
        }

        let mut min_dist = 7u8;
        for dir in BlockDirection::horizontal() {
            let neighbor_pos = pos.offset(dir.to_offset());
            let (neighbor_block, neighbor_state) = world.get_block_and_state(&neighbor_pos);
            if neighbor_block == &Block::SCAFFOLDING {
                let dist = ScaffoldingLikeProperties::from_state_id(neighbor_state.id).distance;
                min_dist = min_dist.min(dist.saturating_add(1));
                if min_dist == 1 {
                    break;
                }
            }
        }
        min_dist.min(7)
    }

    #[must_use]
    pub fn is_bottom(world: &dyn BlockAccessor, pos: &BlockPos, distance: u8) -> bool {
        distance > 0 && world.get_block(&pos.down()) != &Block::SCAFFOLDING
    }
}

impl BlockBehaviour for ScaffoldingBlock {
    fn can_place_at(&self, args: CanPlaceAtArgs<'_>) -> bool {
        Self::get_distance(args.block_accessor, args.position) < 7
    }

    fn on_place(&self, args: OnPlaceArgs<'_>) -> BlockStateId {
        let distance = Self::get_distance(args.world, args.position);
        let mut props = ScaffoldingLikeProperties::default(args.block);
        props.distance = distance;
        props.bottom = Self::is_bottom(args.world, args.position, distance);
        props.waterlogged = args.replacing.water_source();
        props.to_state_id(args.block)
    }

    fn placed(&self, args: PlacedArgs<'_>) {
        args.world
            .schedule_block_tick(args.block, *args.position, 1, TickPriority::Normal);
    }

    fn get_state_for_neighbor_update(
        &self,
        args: GetStateForNeighborUpdateArgs<'_>,
    ) -> BlockStateId {
        let props = ScaffoldingLikeProperties::from_state_id(args.state_id);
        if props.waterlogged {
            args.world.schedule_fluid_tick(
                &Fluid::WATER,
                *args.position,
                Fluid::WATER.flow_speed as u8,
                TickPriority::Normal,
            );
        }
        args.world
            .schedule_block_tick(args.block, *args.position, 1, TickPriority::Normal);
        args.state_id
    }

    fn on_scheduled_tick(&self, args: OnScheduledTickArgs<'_>) {
        let state = args.world.get_block_state(args.position);
        let props = ScaffoldingLikeProperties::from_state_id(state.id);
        let distance = Self::get_distance(args.world.as_ref(), args.position);
        let mut new_props = props;
        new_props.distance = distance;
        new_props.bottom = Self::is_bottom(args.world.as_ref(), args.position, distance);
        let new_state_id = new_props.to_state_id(args.block);

        if new_props.distance == 7 {
            if props.distance == 7 {
                FallingEntity::replace_spawn(args.world, *args.position, new_state_id);
            } else {
                args.world
                    .break_block(args.position, None, BlockFlags::NOTIFY_ALL);
            }
        } else if state.id != new_state_id {
            args.world
                .set_block_state(args.position, new_state_id, BlockFlags::NOTIFY_ALL);
        }
    }
}
