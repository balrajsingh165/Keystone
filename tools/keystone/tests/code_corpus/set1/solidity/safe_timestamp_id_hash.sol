// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

contract Orders {
    uint256 private nonce;
    mapping(bytes32 => address) public makerOf;

    function place() external returns (bytes32 orderId) {
        orderId = keccak256(abi.encode(msg.sender, block.timestamp, nonce++));
        makerOf[orderId] = msg.sender;
    }
}
