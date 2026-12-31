// SPDX-License-Identifier: MIT
pragma solidity 0.8.26;

contract Sale {
    uint256 public deadline;
    uint256 private nonce;

    function buy() external payable returns (bytes32) {
        require(block.timestamp <= deadline, "sale over");
        return keccak256(abi.encode(msg.sender, nonce++));
    }
}
