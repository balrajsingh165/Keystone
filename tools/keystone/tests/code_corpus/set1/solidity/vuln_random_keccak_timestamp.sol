// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

contract Raffle {
    address[] public players;

    function draw() external view returns (address) {
        uint256 pick = uint256(keccak256(abi.encodePacked(block.timestamp, msg.sender)));
        return players[pick % players.length];
    }
}
